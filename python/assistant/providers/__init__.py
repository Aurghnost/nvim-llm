from functools import wraps
from typing import Any, Optional

from assistant.providers import anthropic
from assistant.providers import ollama
from assistant.providers import openai

def llm_use(func):
    """Decorator to ensure the LLM assistant is initialized before method execution.

    Args:
        func: The assistant method to wrap.

    Returns:
        Coroutine: The wrapped method as a coroutine.

    Raises:
        None: This decorator does not raise exceptions.
    """
    @wraps(func)
    async def wrapper(self, params: dict[str, Any]):
        await self._get_assistant()
        return await func(self, params)
    return wrapper

def llm_pick(provider: str, model: str, api_key: str = "no-key-required", base_url: str = "") -> Optional[openai.OpenAILLM]:
    """Selects the appropriate LLM provider and returns the corresponding instance.

    Args:
        provider: The LLM provider name (anthropic, ollama, openai).
        model: The model name to use.
        api_key: The API key for the provider (default: "no-key-required").
        base_url: The base URL for the provider (default: empty string).

    Returns:
        Optional[openai.OpenAILLM]: An instance of the selected LLM if provider is "openai", otherwise None.

    Raises:
        ValueError: If the provider is not recognized (anthropic or ollama).

    Note:
        Anthropic LLM interface doesn't support agentic MCP requests yet but supports plain requests.
    """
    match provider:
        case "anthropic":
            raise ValueError("Anthropic LLM API not yet provided")
        case "ollama":
            raise ValueError("Ollama LLM API not yet provided")
        case "openai":
            return openai.OpenAILLM(model, api_key, base_url)
        case _:
            raise ValueError(f"Unknown provider: {provider}")
