
from functools import wraps
from typing import Any

from nvim_llm.providers import anthropic
from nvim_llm.providers import ollama
from nvim_llm.providers import openai

def llm_use(func):
    @wraps(func)
    async def wrapper(self, params: dict[str, Any]):
        await self._get_assistant()
        return await func(self, params)
    return wrapper

def llm_pick(provider:str, model:str, api_key:str = "no-key-required", base_url=""):
    match provider:
        case "anthropic": 
            raise ValueError("Anthropic LLM API not yet provided")
        case "ollama":
            raise ValueError("Ollama LLM API not yet provided")
        case "openai":
            return openai.OpenAILLM(model, api_key, base_url)
        case _:
            raise ValueError(f"Unknown provider: {provider}")

