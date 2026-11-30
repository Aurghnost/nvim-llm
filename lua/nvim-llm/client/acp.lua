local RPC = require("nvim-llm.presentation.jsonrpc2")
local Transport = require("nvim-llm.transport.stdio")
local Client = require("nvim-llm.client.abstract")

--[[
-- Inherited class from Client
--]]
local ACPClient = {}
ACPClient.__index = ACPClient
setmetatable(ACPClient, { __index = Client })

function ACPClient:new(config)
	local obj = setmetatable({}, self)

	obj.config = config
	obj.session_id = nil
	obj.initialized = false

	obj.handlers = {
		["session/update"] = function(params)
			obj:on_session_update(params)
		end,
	}

	obj.transport = Transport:new(config.command, config.args, {
		on_message = function(line)
			obj.rpc:receive(line)
		end,

		on_stderr = function(message)
			if message ~= "" then
				vim.schedule(function()
					vim.notify(message, vim.log.levels.DEBUG)
				end)
			end
		end,
	})

	obj.rpc = RPC:new(obj.transport, obj.handlers)

	return obj
end

function ACPClient:initialize(callback)
	self.rpc:request("initialize", {
		protocolVersion = self.config.protocol_version or 1,

		capabilities = {
			fs = {
				readTextFile = true,
				writeTextFile = true,
			},
		},

		info = {
			name = "CodeAssistant.nvim",
			title = "CodeAssistant",
			version = "0.1.0",
		},
	}, function(result, err)
		if err then
			vim.notify("ACP initialization failed: " .. err.message)
			return
		end

		self.initialized = true

		if callback then
			callback(result)
		end
	end)
end

function ACPClient:start(callback)
	self.transport:start()
	self:initialize(callback)
end

function ACPClient:new_session(cwd, callback)
	assert(self.initialized, "ACP client is not initialized")

	self.rpc:request("session/new", {
		cwd = cwd,
		mcpServers = {},
	}, function(result, err)
		if err then
			vim.notify("Session creation failed: " .. err.message)
			return
		end

		self.session_id = result.sessionId

		if callback then
			callback(result)
		end
	end)
end

function ACPClient:prompt(text, callback)
	assert(self.session_id, "No active ACP session")

	self.rpc:request("session/prompt", {
		sessionId = self.session_id,

		prompt = {
			{
				type = "text",
				text = text,
			},
		},
	}, callback)
end

function ACPClient:cancel()
	if not self.session_id then
		return
	end

	self.rpc:notify("session/cancel", {
		sessionId = self.session_id,
	})
end

function ACPClient:on_session_update(params)
	local update = params.update or {}

	if update.sessionUpdate == "agent_message_chunk" then
		local content = update.content or {}

		if content.type == "text" then
			if self.config.on_text then
				self.config.on_text(content.text)
			end
		end
	end

	if self.config.on_update then
		self.config.on_update(params)
	end
end

function ACPClient:stop()
	self.transport:stop()
end

return ACPClient
