local M = {}

local state = {
	buf = nil,
	win = nil,
	input_buf = nil,
	input_win = nil,
	history = {},
	response = "",
}

local client = require("nvim-llm.client.abstract")
local callbacks_generic = require("nvim-llm.callbacks.generic")
local config = require("nvim-llm.config").get()

function M.append_to_chat(response)
	if callbacks_generic.error_handler(response) then
		return
	end

	local result = response.result or {}
	M.append("Assistant:")
	M.append(result.text)
	M.append("")
end

-- Ajouter du texte à l'historique
function M.append(text)
	if not state.buf or not vim.api.nvim_buf_is_valid(state.buf) then
		return
	end

	vim.bo[state.buf].modifiable = true

	local lines = vim.split(text, "\n", {
		plain = true,
	})

	vim.api.nvim_buf_set_lines(state.buf, -1, -1, false, lines)

	vim.bo[state.buf].modifiable = false

	-- Scroll automatique
	if state.win and vim.api.nvim_win_is_valid(state.win) then
		local count = vim.api.nvim_buf_line_count(state.buf)

		vim.api.nvim_win_set_cursor(state.win, { count, 0 })
	end
end

-- Envoyer le contenu de la zone de saisie
local function submit()
	if not state.input_buf then
		return
	end

	local lines = vim.api.nvim_buf_get_lines(state.input_buf, 0, -1, false)

	local message = table.concat(lines, "\n"):gsub("^%s*(.-)%s*$", "%1")

	if message == "" then
		return
	end

	M.append("You:")
	M.append(message)
	M.append("")

	table.insert(state.history, message)

	-- Vider la zone de saisie
	vim.api.nvim_buf_set_lines(state.input_buf, 0, -1, false, { "" })

	client.request("chat", { text = message }, M.append_to_chat)

	if state.input_win and vim.api.nvim_win_is_valid(state.input_win) then
		vim.api.nvim_set_current_win(state.input_win)
	end
end

-- Créer l'interface
function M.open()
	if state.win and vim.api.nvim_win_is_valid(state.win) then
		vim.api.nvim_set_current_win(state.input_win)
		return
	end

	-- History Window :
	vim.cmd("botright vsplit")

	state.win = vim.api.nvim_get_current_win()

	vim.api.nvim_win_set_width(state.win, config.chat_win.width)

	-- History Buffer :
	state.buf = vim.api.nvim_create_buf(false, true)
	vim.api.nvim_win_set_buf(state.win, state.buf)

	vim.bo[state.buf].buftype = "nofile"
	vim.bo[state.buf].bufhidden = "hide"
	vim.bo[state.buf].swapfile = false
	vim.bo[state.buf].modifiable = false

	vim.wo[state.win].wrap = true
	vim.wo[state.win].number = false
	vim.wo[state.win].relativenumber = false

	M.append("=== CHAT SESSION ===")
	M.append("")

	-- Input Buffer :
	state.input_buf = vim.api.nvim_create_buf(false, true)

	vim.bo[state.input_buf].buftype = "acwrite"
	vim.bo[state.input_buf].bufhidden = "hide"
	vim.bo[state.input_buf].filetype = "markdown"
	vim.bo[state.input_buf].swapfile = false

	-- Input Window :
	vim.api.nvim_set_current_win(state.win)
	vim.cmd("split")

	state.input_win = vim.api.nvim_get_current_win()

	vim.api.nvim_win_set_buf(state.input_win, state.input_buf)

	vim.api.nvim_win_set_height(state.input_win, config.chat_win.input_height)

	vim.wo[state.input_win].number = false
	vim.wo[state.input_win].relativenumber = false
	vim.wo[state.input_win].wrap = true

	-- Enter en mode normal pour envoyer
	vim.keymap.set("n", "<CR>", submit, {
		buffer = state.input_buf,
		desc = "Send chat message",
	})

	vim.api.nvim_set_current_win(state.input_win)
	vim.cmd("startinsert")
end

-- Fermer le panneau
function M.close()
	if state.win and vim.api.nvim_win_is_valid(state.win) then
		vim.api.nvim_win_close(state.win, true)
	end

	if state.input_win and vim.api.nvim_win_is_valid(state.input_win) then
		vim.api.nvim_win_close(state.input_win, true)
	end

	state.win = nil
	state.input_win = nil
end

return M
