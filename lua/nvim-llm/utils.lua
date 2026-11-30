M = {}

function M.get_visual_selection()
	local start_pos = vim.fn.getpos("v")
	local end_pos = vim.fn.getpos(".")

	-- local mode = vim.fn.visualmode()

	local text = vim.api.nvim_buf_get_text(
		0,
		math.min(start_pos[2], end_pos[2]) - 1,
		math.min(start_pos[3], end_pos[3]) - 1,
		math.max(start_pos[2], end_pos[2]) - 1,
		math.max(start_pos[3], end_pos[3]),
		{}
	)

	return table.concat(text, "\n")
end

return M
