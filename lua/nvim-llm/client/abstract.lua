local Transport = require("nvim-llm.transport.stdio")
local RPC = require("nvim-llm.presentation.jsonrpc2")

---@diagnostic disable: unused-local
--[[
Abstract Class for Client 

Inherited classes define the used protocol
	
--]]
local Client = {}
Client.__index = Client

function Client:new(config)
	local obj = setmetatable({}, self)

	obj.config = config
	obj.session_id = nil
	obj.initialized = false

	obj.handlers = {}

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

function Client:start(callback)
	self.transport:start()
end

function Client:new_session(cwd, callback) end

function Client:prompt(text, callback) end

function Client:ping(text, callback) end

function Client:echo(text, callback) end

function Client:cancel() end

function Client:on_session_update(params) end

function Client:stop()
	self.transport:stop()
end

return Client
---@diagnostic enable: unused-local
