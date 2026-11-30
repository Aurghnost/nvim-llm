--[[
JSON Remote Procedure Call Interface

--]]
local JsonRPC = {}
JsonRPC.__index = JsonRPC

function JsonRPC:new(transport, handlers)
	local obj = setmetatable({}, self)

	obj.transport = transport
	obj.handlers = handlers or {}
	obj.next_id = 0
	obj.pending = {}

	return obj
end

function JsonRPC:request(method, params, callback)
	self.next_id = self.next_id + 1

	local id = self.next_id

	self.pending[id] = callback or function() end

	self.transport:send({
		jsonrpc = "2.0",
		id = id,
		method = method,
		params = params or {},
	})

	return id
end

function JsonRPC:notify(method, params)
	self.transport:send({
		jsonrpc = "2.0",
		method = method,
		params = params or {},
	})
end

function JsonRPC:respond(id, result)
	self.transport:send({
		jsonrpc = "2.0",
		id = id,
		result = result or {},
	})
end

function JsonRPC:respond_error(id, code, message)
	self.transport:send({
		jsonrpc = "2.0",
		id = id,
		error = {
			code = code,
			message = message,
		},
	})
end

function JsonRPC:receive(line)
	local ok, message = pcall(vim.json.decode, line)

	if not ok then
		vim.schedule(function()
			vim.notify("Invalid JSON: " .. tostring(message))
		end)
		return
	end

	-- Response to a request initiated by this client.
	if message.id ~= nil and message.method == nil then
		local callback = self.pending[message.id]

		if callback then
			self.pending[message.id] = nil

			vim.schedule(function()
				callback(message.result, message.error)
			end)
		end

		return
	end

	-- Request initiated by the agent.
	if message.method and message.id ~= nil then
		local handler = self.handlers[message.method]

		if handler then
			handler(message.params or {}, function(result, err)
				if err then
					self:respond_error(message.id, err.code or -32603, err.message or "Internal error")
				else
					self:respond(message.id, result)
				end
			end)
		else
			self:respond_error(message.id, -32601, "Method not implemented: " .. message.method)
		end

		return
	end

	-- Notification initiated by the agent.
	if message.method then
		local handler = self.handlers[message.method]

		if handler then
			handler(message.params or {})
		end
	end
end

return JsonRPC
