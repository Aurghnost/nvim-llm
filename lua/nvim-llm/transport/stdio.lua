local Transport = require("nvim-llm.transport.abstract")

--[[
-- Inherited class from Client
--]]
local StdIO = {}
StdIO.__index = StdIO
setmetatable(StdIO, { __index = Transport })

function StdIO:new(command, args, callbacks)
	local obj = setmetatable({}, self)

	obj.command = command
	obj.args = args or {}
	obj.callbacks = callbacks or {}
	obj.job_id = nil
	obj.buffer = ""

	return obj
end

function StdIO:start()
	self.job_id = vim.fn.jobstart(vim.list_extend({ self.command }, self.args), {
		stdout_buffered = false,
		stderr_buffered = false,

		on_stdout = function(_, data)
			self:_on_stdout(data)
		end,

		on_stderr = function(_, data)
			if self.callbacks.on_stderr then
				self.callbacks.on_stderr(table.concat(data, "\n"))
			end
		end,

		on_exit = function(_, code)
			self.job_id = nil

			if self.callbacks.on_exit then
				self.callbacks.on_exit(code)
			end
		end,
	})

	if self.job_id <= 0 then
		error("Unable to start agent process")
	end

	return self.job_id
end

function StdIO:_on_stdout(data)
	if not data then
		return
	end

	self.buffer = self.buffer .. table.concat(data, "\n")

	while true do
		local pos = self.buffer:find("\n", 1, true)

		if not pos then
			break
		end

		local line = self.buffer:sub(1, pos - 1)
		self.buffer = self.buffer:sub(pos + 1)

		if line ~= "" and self.callbacks.on_message then
			self.callbacks.on_message(line)
		end
	end
end

function StdIO:send(message)
	assert(self.job_id, "Process is not running")

	local payload = vim.json.encode(message) .. "\n"

	vim.fn.chansend(self.job_id, payload)
end

function StdIO:stop()
	if self.job_id then
		vim.fn.jobstop(self.job_id)
		self.job_id = nil
	end
end

return StdIO
