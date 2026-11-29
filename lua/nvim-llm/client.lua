local M = {}

M.STATUS = {
	OK = "ok",
	ERROR = "error",
}
-- local uv = vim.uv or vim.loop

-- Déterminer automatiquement la racine du plugin.
local config = require("nvim-llm.config").get()
local source = debug.getinfo(1, "S").source:sub(2)
local lua_dir = vim.fn.fnamemodify(source, ":p:h:h")
local plugin_root = vim.fn.fnamemodify(lua_dir, ":h")
local python_dir = plugin_root .. "/python"
local backend = python_dir .. "/server.py"

-- local venv_python = python_dir .. "/.venv/bin/python"

local next_id = 0
local python_job = nil
local bootstrap_job = nil

local state = "stopped"

local pending = {}
local queue = {}
local stdout_buffer = ""

-- Afficher les erreurs dans Neovim.
function M.notify(message, level)
	vim.schedule(function()
		vim.notify("[nvim-llm] " .. message, level or vim.log.levels.INFO)
	end)
end

function M.configure() end

local function bootstrap_environment()
	if state ~= "stopped" then
		return
	end

	state = "bootstrapping"

	local uv_bin = config.uv

	if uv_bin == "" then
		state = "stopped"

		M.notify("UV not found. Please install Astral UV.", vim.log.levels.ERROR)

		return
	end

	bootstrap_job = vim.fn.jobstart({
		uv_bin,
		"sync",
		"--locked",
		"--project",
		python_dir,
	}, {
		cwd = python_dir,

		stdout_buffered = true,
		stderr_buffered = true,

		on_stdout = function(_, data)
			for _, line in ipairs(data or {}) do
				if line ~= "" then
					M.notify(line)
				end
			end
		end,

		on_stderr = function(_, data)
			for _, line in ipairs(data or {}) do
				if line ~= "" then
					M.notify(line, vim.log.levels.WARN)
				end
			end
		end,

		on_exit = function(_, code, _)
			bootstrap_job = nil

			if code ~= 0 then
				state = "stopped"

				M.notify("UV synchronization failed", vim.log.levels.ERROR)

				local requests = queue
				queue = {}

				for _, item in ipairs(requests) do
					pending[item.request.id] = nil
				end

				return
			end

			M.start_backend()
		end,
	})

	if bootstrap_job <= 0 then
		bootstrap_job = nil
		state = "stopped"

		M.notify("Unable to start UV", vim.log.levels.ERROR)
	end
end
-- Envoyer une requête au processus Python.
local function send_request(request)
	if not python_job then
		return false
	end

	local encoded = vim.json.encode(request)

	local result = vim.fn.chansend(python_job, encoded .. "\n")

	return result > 0
end

-- Traiter les réponses Python.
local function handle_response(line)
	if line == "" then
		return
	end

	local ok, response = pcall(vim.json.decode, line)

	if not ok then
		M.notify("Invalid JSON from Python: " .. line, vim.log.levels.ERROR)
		return
	end

	local callback = pending[response.id]

	if not callback then
		return
	end

	pending[response.id] = nil

	vim.schedule(function()
		callback(response)
	end)
end

--[[
Traitement des données reçues du serveur sur stdout.
--]]
local function on_stdout(_, data, _)
	if not data then
		return
	end

	stdout_buffer = stdout_buffer .. table.concat(data, "\n")

	while true do
		local pos = stdout_buffer:find("\n", 1, true)

		if not pos then
			break
		end

		local line = stdout_buffer:sub(1, pos - 1)

		stdout_buffer = stdout_buffer:sub(pos + 1)

		handle_response(line)
	end
end

-- Envoyer les requêtes en attente.
local function flush_queue()
	local requests = queue
	queue = {}

	for _, item in ipairs(requests) do
		if not send_request(item.request) then
			pending[item.request.id] = nil
			M.notify("Unable to write to Python stdin", vim.log.levels.ERROR)
		end
	end
end

-- Démarrer le processus Python persistant.
function M.start_backend()
	if state == "running" then
		return
	end

	state = "starting"

	stdout_buffer = ""

	python_job = vim.fn.jobstart({
		config.uv,
		"run",
		backend,
	}, {
		stdin = "pipe",
		stdout_buffered = false,
		stderr_buffered = false,

		on_stdout = on_stdout,

		on_stderr = function(_, data)
			if data and #data > 0 then
				local message = table.concat(data, "\n")
				if message ~= "" then
					M.notify(message, vim.log.levels.WARN)
				end
			end
		end,
		on_exit = function(_, code, _)
			python_job = nil
			state = "stopped"

			for id, _ in pairs(pending) do
				pending[id] = nil
			end

			if code ~= 0 then
				M.notify("Python backend exited with code " .. code, vim.log.levels.ERROR)
			end
		end,
	})

	if python_job <= 0 then
		python_job = nil
		state = "stopped"

		M.notify("Unable to start Python backend", vim.log.levels.ERROR)

		return
	end

	state = "running"

	flush_queue()

	M.notify("Python backend started")

	return python_job
end

function M.request_on_selection(method, params, callback)
	local start_pos = vim.fn.getpos("'<")
	local end_pos = vim.fn.getpos("'>")

	local lines = vim.api.nvim_buf_get_text(0, start_pos[2] - 1, start_pos[3] - 1, end_pos[2] - 1, end_pos[3], {})

	local code = table.concat(lines, "\n")

	params.code = code
	params.language = vim.bo.filetype
	params.style = config.assistant.style

	return M.request(method, params, callback)
end

function M.request_on_cursor(method, params, callback)
	params.language = vim.bo.filetype
	params.style = config.assistant.style

	return M.request(method, params, callback)
end

-- API publique : envoyer une requête Python.
function M.request(method, params, callback)
	next_id = next_id + 1

	local request = {
		id = next_id,
		method = method,
		params = params or vim.empty_dict(),
	}

	pending[request.id] = callback

	if state == "running" then
		if not send_request(request) then
			pending[request.id] = nil
			M.notify("Unable to write to Python stdin", vim.log.levels.ERROR)
		end

		return request.id
	end

	table.insert(queue, {
		request = request,
		callback = callback,
	})

	if state == "stopped" then
		bootstrap_environment()
	end

	return request.id
end
-- Arrêter proprement le processus.
function M.stop()
	if bootstrap_job then
		vim.fn.jobstop(bootstrap_job)
		bootstrap_job = nil
	end

	if python_job then
		M.request("stop", nil, nil)
		python_job = nil
	end

	state = "stopped"
end

-- Exposer quelques informations de diagnostic.
function M.status()
	return {
		state = state,
		job = python_job,
		pending = vim.tbl_count(pending),
		queued = #queue,
	}
end

vim.api.nvim_create_autocmd("VimLeavePre", {
	callback = function()
		M.stop()
	end,
})

return M
