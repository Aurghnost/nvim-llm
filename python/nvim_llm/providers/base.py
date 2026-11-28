from abc import ABC, abstractmethod
from typing import Any

class BaseLLM(ABC):
    def __init__(self, model:str, api_key:str | None):
        self.model = model
        self.api_key = os.environ.get("OPENAI_API_KEY") if api_key is None else api_key

    @abstractmethod
    async def request(client, model:str, messages:list[dict[str, Any]]) -> dict[str, Any]:
        pass

    @abstractmethod
    def close():
        """
        Free the LLM interface resources
        """
        pass
