local M = {}

function M.setup(opts)
	require("nvim-llm.config").setup(opts)
	require("nvim-llm.client").configure()
	require("nvim-llm.commands").register()
end

return M
