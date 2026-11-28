local M = {}

function M.setup(opts)
	require("nvim-llm.config").setup(opts)
	require("nvim-llm.core.client").configure()
	require("nvim-llm.commands").register()
end

return M
