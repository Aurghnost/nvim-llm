-- protect the plugin from being loaded twice usign head guard
if vim.g.loaded_nvim_llm then
	return
end

vim.g.loaded_nvim_llm = true

-- Loading the main module
local ok, nvim_llm = pcall(require, "nvim-llm")

if not ok then
	vim.notify("Error loading nvim-llm: " .. tostring(nvim_llm), vim.log.levels.ERROR)
	vim.g.loaded_nvim_llm = nil
	return
end

-- Initialisation du plugin
nvim_llm.setup()
