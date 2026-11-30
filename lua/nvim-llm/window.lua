local config = require("nvim-llm.config").get()

local ChatWindow = {}
ChatWindow.__index = ChatWindow

function ChatWindow:new(client)
	local obj = setmetatable({}, self)

	obj.client = client
	obj.buf = nil
	obj.win = nil
	obj.input_buf = nil
	obj.input_win = nil
	obj.history = {}
	obj.response = ""

	return obj
end

function ChatWindow:append_to_chat(result, error)
	if error then
		vim.notify("Backend error [code " .. error.code .. "]: " .. error.message, vim.log.levels.ERROR)
		return
	end
	self:append("Assistant:")
	self:append(result.text)
	self:append("")
end

-- Ajouter du texte à l'historique
function ChatWindow:append(text)
	if not self.buf or not vim.api.nvim_buf_is_valid(self.buf) then
		return
	end

	vim.bo[self.buf].modifiable = true

	local lines = vim.split(text, "\n", {
		plain = true,
	})

	vim.api.nvim_buf_set_lines(self.buf, -1, -1, false, lines)

	vim.bo[self.buf].modifiable = false

	-- Scroll automatique
	if self.win and vim.api.nvim_win_is_valid(self.win) then
		local count = vim.api.nvim_buf_line_count(self.buf)

		vim.api.nvim_win_set_cursor(self.win, { count, 0 })
	end
end

-- Envoyer le contenu de la zone de saisie
function ChatWindow:submit()
	if not self.input_buf then
		return
	end

	local lines = vim.api.nvim_buf_get_lines(self.input_buf, 0, -1, false)

	local message = table.concat(lines, "\n"):gsub("^%s*(.-)%s*$", "%1")

	if message == "" then
		return
	end

	self:append("You:")
	self:append(message)
	self:append("")

	table.insert(self.history, message)

	-- Vider la zone de saisie
	vim.api.nvim_buf_set_lines(self.input_buf, 0, -1, false, { "" })

	self.client:prompt(message, function(result, error)
		self:append_to_chat(result, error)
	end)

	if self.input_win and vim.api.nvim_win_is_valid(self.input_win) then
		vim.api.nvim_set_current_win(self.input_win)
	end
end

-- Créer l'interface
function ChatWindow:open()
	if self.win and vim.api.nvim_win_is_valid(self.win) then
		vim.api.nvim_set_current_win(self.input_win)
		return
	end

	-- History Window :
	vim.cmd("botright vsplit")

	self.win = vim.api.nvim_get_current_win()

	vim.api.nvim_win_set_width(self.win, config.chat_win.width)

	-- History Buffer :
	self.buf = vim.api.nvim_create_buf(false, true)
	vim.api.nvim_win_set_buf(self.win, self.buf)

	vim.bo[self.buf].buftype = "nofile"
	vim.bo[self.buf].bufhidden = "hide"
	vim.bo[self.buf].swapfile = false
	vim.bo[self.buf].modifiable = false

	vim.wo[self.win].wrap = true
	vim.wo[self.win].number = false
	vim.wo[self.win].relativenumber = false

	self:append("=== CHAT SESSION ===")
	self:append("")

	-- Input Buffer :
	self.input_buf = vim.api.nvim_create_buf(false, true)

	vim.bo[self.input_buf].buftype = "acwrite"
	vim.bo[self.input_buf].bufhidden = "hide"
	vim.bo[self.input_buf].filetype = "markdown"
	vim.bo[self.input_buf].swapfile = false

	-- Input Window :
	vim.api.nvim_set_current_win(self.win)
	vim.cmd("split")

	self.input_win = vim.api.nvim_get_current_win()

	vim.api.nvim_win_set_buf(self.input_win, self.input_buf)

	vim.api.nvim_win_set_height(self.input_win, config.chat_win.input_height)

	vim.wo[self.input_win].number = false
	vim.wo[self.input_win].relativenumber = false
	vim.wo[self.input_win].wrap = true

	-- Enter en mode normal pour envoyer
	vim.keymap.set("n", "<CR>", function()
		self:submit()
	end, {
		buffer = self.input_buf,
		desc = "Send chat message",
	})

	vim.api.nvim_set_current_win(self.input_win)
	vim.cmd("startinsert")
end

-- Fermer le panneau
function ChatWindow:close()
	if self.win and vim.api.nvim_win_is_valid(self.win) then
		vim.api.nvim_win_close(self.win, true)
	end

	if self.input_win and vim.api.nvim_win_is_valid(self.input_win) then
		vim.api.nvim_win_close(self.input_win, true)
	end

	self.win = nil
	self.input_win = nil
end

return ChatWindow
