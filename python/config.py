from pathlib import Path

# global path values
RESSOURCES_DIR = Path(__file__).parent / "resources"
PROMPTS_DIR = RESSOURCES_DIR / "prompts"

# Default model values
DEFAULT_PROVIDER_API = "openai"
DEFAULT_MODEL = "local-model"
DEFAULT_API_KEY = "no-key-required"
DEFAULT_BASE_URL = "localhost:9931"
DEFAULT_MCP_CONFIG_FILE = RESSOURCES_DIR / "mcp_config_default.json"
