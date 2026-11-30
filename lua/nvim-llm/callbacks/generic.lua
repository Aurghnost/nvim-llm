M = {}

function M.ignore(_) end

function M.notify(result, error)
	if error then
		vim.notify("Backend error [code " .. error.code .. "]: " .. error.message, vim.log.levels.ERROR)
		return
	end
	local message = vim.inspect(result)
	vim.notify(tostring(message), vim.log.levels.INFO, { title = "nvim-llm" })
end

return M
