M = {}

function M.get_visual_selection()
	local start_pos = vim.fn.getpos("'<")
	local end_pos = vim.fn.getpos("'>")
	local mode = vim.fn.visualmode()

	local start_line, end_line = start_pos[2] - 1, end_pos[2] - 1
	local start_col, end_col = start_pos[3] - 1, end_pos[3] - 1

	local lines = vim.api.nvim_buf_get_text(0, start_line, 0, end_line, -1, {})

	-- Line selection mode
	if mode == "V" then
		return table.concat(lines, "\n")
	end

	-- Characters selection mode
	if mode == "v" then
		local first = vim.api.nvim_buf_get_lines(0, start_line, start_line + 1, false)[1]
		local last = vim.api.nvim_buf_get_lines(0, end_line, end_line + 1, false)[1]

		local reversed = start_line > end_line or (start_line == end_line and start_col > end_col)

		if reversed then
			start_line, end_line = end_line, start_line
			start_col, end_col = end_col, start_col
			first, last = last, first
		end

		local result = vim.api.nvim_buf_get_text(0, start_line, start_col, end_line, end_col + 1, {})

		return table.concat(result, "\n")
	end

	-- Block selection mode
	if mode == "\22" then
		local left = math.min(start_col, end_col)
		local right = math.max(start_col, end_col) + 1

		local result = {}

		for line = math.min(start_line, end_line), math.max(start_line, end_line) do
			local text = vim.api.nvim_buf_get_lines(0, line, line + 1, false)[1]
			table.insert(result, text:sub(left + 1, right))
		end

		return table.concat(result, "\n")
	end

	return ""
end
return M
