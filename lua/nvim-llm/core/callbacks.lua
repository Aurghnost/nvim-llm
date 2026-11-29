M = {}

M.STATUS = {
	OK = "ok",
	ERROR = "error",
}

function M.ignore(response)
	if response.status == M.STATUS.ERROR then
		vim.notify("Backend error: " .. response.result.message, vim.log.levels.ERROR)
	end
end

function M.notify(response)
	if response.status == M.STATUS.ERROR then
		vim.notify("Backend error: " .. response.result.message, vim.log.levels.ERROR)
		return
	end

	local result = response.result or {}
	local message = result.text or result.status or vim.inspect(result)
	vim.notify(tostring(message), vim.log.levels.INFO, { title = "nvim-llm" })
end

local function selection_replacement(replacement_lines)
	local start_pos = vim.fn.getpos("'<")
	local end_pos = vim.fn.getpos("'>")

	local buf = vim.api.nvim_get_current_buf()

	local start_row = start_pos[2] - 1
	local start_col = start_pos[3] - 1
	local end_row = end_pos[2] - 1
	local end_col = end_pos[3]

	-- Récupérer les lignes du buffer
	local lines = vim.api.nvim_buf_get_lines(buf, 0, -1, false)

	-- Borner les colonnes aux limites des lignes
	start_col = math.min(start_col, #lines[start_row + 1])
	end_col = math.min(end_col, #lines[end_row + 1])
	vim.api.nvim_buf_set_text(buf, start_row, start_col, end_row, end_col, replacement_lines)
end

function M.selection_replacement(response)
	if response.status == M.STATUS.ERROR then
		vim.notify("Backend error: " .. response.result.message, vim.log.levels.ERROR)
		return
	end

	local result = response.result or {}
	local replacement = result.text or result.status or vim.inspect(result)

	local lines = vim.split(replacement, "\n", {
		plain = true,
	})

	-- Supprimer la première et la dernière ligne
	if #lines >= 2 then
		lines = vim.list_slice(lines, 2, #lines - 1)
	else
		lines = {}
	end

	selection_replacement(lines)
end

return M
