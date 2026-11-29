**DISCLAIMER : 
- STILL IN DEVELOPMENT, LACKS A LOT OF FEATURES
- MOSTLY A TOY LEARNING PROJECT
**

# nvim-llm

Neovim plugin allowing to interact with code assistant through a Python backend to LLM's API.

## Prérequis
- Neovim 0.9+
- Python 3.12+
- uv
- `openai` and `anthropic` Python packages
- `pytest` to run the tests

## Installation with lazy.nvim

```lua
{
	"Aurghnost/nvim-llm.git"
	name = "nvim-llm",
	config = function()
		require("nvim-llm").setup({
			uv = "uv",

			api = {
				provider = M.API.OPENAI,
				model = "local-model",
				api_key = "no-key-required",
				base_url = "localhost:9931",
			},
			keymaps = { ping = "<leader>lp" },
		})
	end,
}
```

## Commands
- `:LLMStart` : starts the Python server backend
- `:LLMStop` : stops the Python server backend
- `:LLMPing` : check the server connection
- `:LLMEcho text` : returns the `text` input
- `:LLMDoc code` : returns a documented version of the `code` input
- `:LLMComplete code` : returns a completion code of the `code` input
- `:LLMRefacto code` : returns a refactored version of the `code` input

## Running the backend only

```bash
uv run /python/server.py
```

## Running Python tests

```bash
uv pip install pytest
pytest
```

# Configuration

Configuring to use OpenAI API:
```lua

local config = require("nvim-llm.config")
config.setup({
    api = {
        provider = config.API.OPENAI,
        model = "local-model",
    },
})
```
Configuring to use Anthropic API:
```lua

local config = require("nvim-llm.config")
config.setup({
    api = {
        provider = config.API.ANTHROPIC,
        model = "local-model"
    },
})
```

