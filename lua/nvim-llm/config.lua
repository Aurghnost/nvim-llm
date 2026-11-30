local M = {}

-- Enumération des fournisseurs d'API
M.API = {
	OPENAI = "openai",
	ANTHROPIC = "anthropic",
	OLLAMA = "ollama",
}

-- Configuration par défaut
M.defaults = {
	uv = "uv",

	llm = {
		provider = M.API.OPENAI,
		model = "local-model",
		api_key = "no-key-required",
		base_url = "localhost:9931",
	},

	api = {
		protocol = "simple",
		protocol_version = "1",
	},

	assistant = {
		style = "google",
	},

	chat_win = {
		width = 50,
		input_height = 3,
	},

	keymaps = { ping = "<leader>lp" },
}

local options = vim.deepcopy(M.defaults)

function M.setup(user_options)
	options = vim.tbl_deep_extend("force", vim.deepcopy(M.defaults), user_options or {})

	-- Vérification du fournisseur
	local valid_provider = false

	for _, provider in pairs(M.API) do
		if options.llm.provider == provider then
			valid_provider = true
			break
		end
	end

	assert(valid_provider, "Invalid API provider: " .. tostring(options.llm.provider))

	assert(type(options.llm.model) == "string" and options.llm.model ~= "", "Model name must be specified")
end

function M.get()
	return options
end

return M
