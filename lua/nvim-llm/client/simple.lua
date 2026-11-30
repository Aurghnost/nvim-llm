local Transport = require("nvim-llm.transport.stdio")
local RPC = require("nvim-llm.presentation.jsonrpc2")
local Client = require("nvim-llm.client.abstract")

local utils = require("nvim-llm.utils")

--[[
-- Inherited class from Client
--]]
local SimpleClient = {}
SimpleClient.__index = SimpleClient
setmetatable(SimpleClient, { __index = Client })

function SimpleClient:new(config)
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

function SimpleClient:start(callback)
	self.transport:start()

	self.rpc:request("initialize", {
		info = {
			name = "nvim-llm.nvim",
			title = "NeoVim LLM Code Assistant Integration",
			version = "0.1.0",
		},
		config = {
			protocol = "simple",
		},
	}, function(result, err)
		if err then
			vim.notify("Transport layer initialization failed: " .. err.message)
			return
		end

		self.initialized = true

		if callback then
			callback(result)
		end
	end)
end

function SimpleClient:prompt(text, callback)
	self.rpc:request("prompt", {
		text = text,
	}, callback)
end

function SimpleClient:ping(_, callback)
	self.rpc:request("ping", vim.empty_dict(), callback)
end

function SimpleClient:echo(params, callback)
	self.rpc:request("echo", params, callback)
end

function SimpleClient:doc(params, callback)
	local code = utils.get_visual_selection()
	params.code = code
	params.language = vim.bo.filetype
	params.style = self.config.style
	self.rpc:request("doc", params, callback)
end

function SimpleClient:refacto(params, callback)
	local code = utils.get_visual_selection()
	params.code = code
	params.language = vim.bo.filetype
	params.style = self.config.style
	self.rpc:request("refacto", params, callback)
end

function SimpleClient:on_session_update(params)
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

return SimpleClient
