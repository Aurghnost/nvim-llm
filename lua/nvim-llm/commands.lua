local M = {}

local client = require("nvim-llm.client")

local callbacks_generic = require("nvim-llm.callbacks.generic")
local callbacks_replace = require("nvim-llm.callbacks.replace")
local config = require("nvim-llm.config").get()
local window = require("nvim-llm.ui.window")

function M.register()
	vim.api.nvim_create_user_command("LLMStart", function()
		local ok, err = pcall(client.start_backend)

		if ok then
			vim.notify(
				"Python backend started:" .. config.api.provider .. " / " .. config.api.model,
				vim.log.levels.INFO,
				{ title = "nvim-llm" }
			)
			window.open()
		else
			vim.notify(tostring(err), vim.log.levels.ERROR, { title = "nvim-llm" })
		end
	end, {
		nargs = 0,
		desc = "Démarrer le backend LLM",
	})

	vim.api.nvim_create_user_command("LLMStop", function()
		client.stop()
		window.close()
		vim.notify("Python backend stopped", vim.log.levels.INFO, { title = "nvim-llm" })
	end, {})

	vim.api.nvim_create_user_command("LLMPing", function()
		client.request("ping", nil, callbacks_generic.notify)
	end, {})

	vim.api.nvim_create_user_command("LLMEcho", function(opts)
		client.request("echo", { text = opts.args }, callbacks_generic.notify)
	end, { nargs = "+" })

	vim.api.nvim_create_user_command("LLMDoc", function(opts)
		client.request_on_selection("doc", { options = opts.args }, callbacks_replace.selection_replacement)
	end, { range = "%" })

	vim.api.nvim_create_user_command("LLMComplete", function(opts)
		client.request_on_selection("complete", { options = opts.args }, callbacks_generic.ignore)
	end, { range = "%" })

	vim.api.nvim_create_user_command("LLMRefacto", function(opts)
		client.request_on_selection("refacto", { options = opts.args }, callbacks_replace.selection_replacement)
	end, { range = "%" })

	if config.keymaps and config.keymaps.ping then
		vim.keymap.set("n", config.keymaps.ping, "<cmd>LLMPing<cr>", {
			desc = "",
			silent = true,
		})
	end
end

return M
