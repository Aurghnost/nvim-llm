local M = {}

local callbacks_generic = require("nvim-llm.callbacks.generic")
local callbacks_replace = require("nvim-llm.callbacks.replace")
local config = require("nvim-llm.config").get()

local source = debug.getinfo(1, "S").source:sub(2)
local lua_dir = vim.fn.fnamemodify(source, ":p:h:h")
local plugin_root = vim.fn.fnamemodify(lua_dir, ":h")
local python_dir = plugin_root .. "/python"
local backend = python_dir .. "/main.py"

local client = require("nvim-llm.client." .. config.api.protocol):new({
	protocol_version = config.api.protocol_version,
	command = "uv",
	args = {
		"run",
		backend,
		config.api.protocol,
	},
})

local window = require("nvim-llm.window"):new(client)

function M.register()
	vim.api.nvim_create_user_command("LLMStart", function()
		client:start(nil)
		window:open()
		vim.notify("Python backend started", vim.log.levels.INFO, { title = "nvim-llm" })
	end, {
		nargs = 0,
		desc = "Démarrer le backend LLM",
	})

	vim.api.nvim_create_user_command("LLMStop", function()
		client:stop()
		window:close()
		vim.notify("Python backend stopped", vim.log.levels.INFO, { title = "nvim-llm" })
	end, {})

	vim.api.nvim_create_user_command("LLMPing", function()
		client:ping(nil, callbacks_generic.notify)
	end, {})

	vim.api.nvim_create_user_command("LLMEcho", function(opts)
		client:echo({ text = opts.args }, callbacks_generic.notify)
	end, { nargs = "+" })

	vim.api.nvim_create_user_command("LLMDoc", function(opts)
		client:doc({ options = opts.args }, callbacks_replace.selection_replacement)
	end, { range = "%" })

	-- vim.api.nvim_create_user_command("LLMComplete", function(opts)
	-- 	client.request_on_selection("complete", { options = opts.args }, callbacks_generic.ignore)
	-- end, { range = "%" })

	vim.api.nvim_create_user_command("LLMRefacto", function(opts)
		client:refacto({ options = opts.args }, callbacks_replace.selection_replacement)
	end, { range = "%" })

	if config.keymaps and config.keymaps.ping then
		vim.keymap.set("n", config.keymaps.ping, "<cmd>LLMPing<cr>", {
			desc = "",
			silent = true,
		})
	end
end

return M
