local M = {}

local STATUS = {
	OK = "ok",
	ERROR = "error",
}
local function show_result(response)
	if response.status == STATUS.ERROR then
		vim.notify("Backend error: " .. response.result.message, vim.log.levels.ERROR)
		return
	end

	local result = response.result or {}
	local message = result.text or result.status or vim.inspect(result)
	vim.notify(tostring(message), vim.log.levels.INFO, { title = "nvim-llm" })
end

function M.register()
	local client = require("nvim-llm.core.client")
	local config = require("nvim-llm.config").get()

	vim.api.nvim_create_user_command("LLMStart", function()
		local ok, err = pcall(client.start_backend)

		if ok then
			vim.notify(
				"Python backend started:" .. config.api.provider .. " / " .. config.api.model,
				vim.log.levels.INFO,
				{ title = "nvim-llm" }
			)
		else
			vim.notify(tostring(err), vim.log.levels.ERROR, { title = "nvim-llm" })
		end
	end, {
		nargs = 0,
		desc = "Démarrer le backend LLM",
	})

	vim.api.nvim_create_user_command("LLMStop", function()
		client.stop()
		vim.notify("Python backend stopped", vim.log.levels.INFO, { title = "nvim-llm" })
	end, {})

	vim.api.nvim_create_user_command("LLMPing", function()
		client.request("ping", nil, show_result)
	end, {})

	vim.api.nvim_create_user_command("LLMEcho", function(opts)
		client.request("echo", { text = opts.args }, show_result)
	end, { nargs = "+" })

	vim.api.nvim_create_user_command("LLMDoc", function(opts)
		client.request_on_selection("doc", { options = opts.args }, show_result)
	end, { nargs = "+" })

	vim.api.nvim_create_user_command("LLMComplete", function(opts)
		client.request_on_selection("complete", { options = opts.args }, show_result)
	end, { nargs = "+" })

	vim.api.nvim_create_user_command("LLMRefacto", function(opts)
		client.request_on_selection("refacto", { options = opts.args }, show_result)
	end, { nargs = "+" })

	if config.keymaps and config.keymaps.ping then
		vim.keymap.set("n", config.keymaps.ping, "<cmd>LLMPing<cr>", {
			desc = "",
			silent = true,
		})
	end
end

return M
