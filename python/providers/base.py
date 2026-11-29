import os
from abc import ABC, abstractmethod
from typing import Any

class BaseLLM(ABC):
    def __init__(self, model:str, api_key:str = "no-key-required", base_url = ""):
        self.model = model
        self.api_key = os.environ.get("OPENAI_API_KEY") if api_key is None else api_key
        self.base_url = base_url

    @abstractmethod
    async def request(self, instructions: str, content: str) -> str:
        pass

    @abstractmethod
    async def agent_request(
        self,
        instructions: str,
        messages: list,
        tools: list,
    ):
        pass

    @abstractmethod
    def close():
        """
        Free the LLM interface resources
        """
        pass
