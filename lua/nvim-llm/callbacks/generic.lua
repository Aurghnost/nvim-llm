M = {}

local client = require("nvim-llm.client")

function M.ignore(_) end

function M.error_handler(response)
	if response.status == client.STATUS.ERROR then
		vim.notify("Backend error: " .. response.result.message, vim.log.levels.ERROR)
		return true
	end
	return false
end

function M.notify(response)
	if M.error_handler(response) then
		return
	end

	local result = response.result or {}
	local message = result.text or result.status or vim.inspect(result)
	vim.notify(tostring(message), vim.log.levels.INFO, { title = "nvim-llm" })
end

return M
