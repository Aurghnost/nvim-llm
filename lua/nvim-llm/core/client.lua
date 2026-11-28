local M = {}

local job_id = nil
local next_id = 0
local pending = {}
local stdout_buffer = ""

local function notify(message, level)
	vim.schedule(function()
		vim.notify(message, level or vim.log.levels.INFO, { title = "nvim-llm" })
	end)
end

local function fail_pending(message)
	local callbacks = pending
	pending = {}
	for _, callback in pairs(callbacks) do
		vim.schedule(function()
			callback({ error = { message = message } })
		end)
	end
end

local function handle_line(line)
	if line == "" then
		return
	end

	local ok, response = pcall(vim.json.decode, line)
	if not ok or type(response) ~= "table" then
		notify("Invalid JSONL response from backend", vim.log.levels.ERROR)
		return
	end

	local callback = pending[response.id]
	if callback then
		pending[response.id] = nil
		vim.schedule(function()
			callback(response)
		end)
	end
end

local function on_stdout(_, data)
	if not data then
		return
	end
	stdout_buffer = stdout_buffer .. table.concat(data, "\n")

	while true do
		local newline = stdout_buffer:find("\n", 1, true)
		if not newline then
			break
		end

		local line = stdout_buffer:sub(1, newline - 1)
		stdout_buffer = stdout_buffer:sub(newline + 1)
		handle_line(line)
	end
end

function M.configure() end

function M.is_running()
	return job_id ~= nil and vim.fn.jobwait({ job_id }, 0)[1] == -1
end

function M.start()
	if M.is_running() then
		return job_id
	end

	local config = require("nvim-llm.config").get()
	local source = debug.getinfo(1, "S").source:sub(2)
	local lua_dir = vim.fn.fnamemodify(source, ":p:h:h")
	local plugin_root = vim.fn.fnamemodify(lua_dir, ":h:h")
	local server = plugin_root .. "/python.nvim_llm.server"

	local command = {
		config.python,
		"run",
		"-m",
		server,
		config.api.provider,
		config.api.model,
	}

	stdout_buffer = ""
	job_id = vim.fn.jobstart(command, {
		stdin = "pipe",
		stdout_buffered = false,
		stderr_buffered = false,

		on_stdout = on_stdout,

		on_stderr = function(_, data)
			if data and #data > 0 then
				local message = table.concat(data, "\n")
				if message ~= "" then
					notify(message, vim.log.levels.WARN)
				end
			end
		end,

		on_exit = function(_, code)
			job_id = nil
			stdout_buffer = ""
			fail_pending("Python backend stopped (code " .. tostring(code) .. ")")
		end,
	})

	if job_id <= 0 then
		local failed_id = job_id
		job_id = nil
		error("Impossible to start the Python backend (job id " .. tostring(failed_id) .. ")")
	end

	return job_id
end

function M.request_on_selection(method, params, callback)
	local start_line = vim.fn.line("'<")
	local end_line = vim.fn.line("'>")

	local lines = vim.api.nvim_buf_get_lines(0, start_line - 1, end_line, false)

	local code = table.concat(lines, "\n")

	params.input = code

	return M.request(method, params, callback)
end

function M.stop()
	if not job_id then
		return
	end
	local current = job_id
	job_id = nil
	vim.fn.jobstop(current)
	fail_pending("Backend stopped")
end

function M.request(method, params, callback)
	assert(type(method) == "string", "method must be a string")
	assert(type(callback) == "function", "callback must be a function")

	if not M.is_running() then
		M.start()
	end

	next_id = next_id + 1
	local id = next_id
	pending[id] = callback

	local request = { id = id, method = method, params = params or {} }
	local ok, encoded = pcall(vim.json.encode, request)

	if not ok then
		pending[id] = nil
		callback({ error = { message = "JSON serialization error: " .. tostring(encoded) } })
		return id
	end

	local sent = vim.fn.chansend(job_id, encoded .. "\n")
	if sent == 0 then
		pending[id] = nil
		callback({ error = { message = "Error sending the JSON line to Python backend" } })
	end

	return id
end

return M
