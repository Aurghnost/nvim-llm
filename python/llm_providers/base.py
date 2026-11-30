import os
from abc import ABC, abstractmethod
from typing import Any, List, Optional

class BaseLLM(ABC):
    """
    Abstract base class for language model clients.
    Subclasses must implement `request` and `agent_request` methods.

    Attributes:
    ----------- 
    model : str
        The model identifier to use.
    api_key : str 
        API key for authentication. 
    base_url : str 
        Base URL for the API. 
    """

    def __init__(self, model: str, api_key: Optional[str] = None, base_url: str = ""):
        """
        Initialize the LLM client.

        Notes:
            - `api_key` is automatically set using `os.environ.get("OPENAI_API_KEY")` if not provided (i.e. None).
            - `base_url` specify the API source
        """
        self.model = model
        self.api_key = api_key
        self.base_url = base_url

    @abstractmethod
    async def request(self, instructions: str, content: str) -> str:
        """
        Send a plain request to the LLM.

        Args:
            instructions: The user's instructions for the task.
            content: The content to generate or process.

        Returns:
            The response string from the LLM.
        """
        pass

    @abstractmethod
    async def agent_request(
        self,
        instructions: str,
        messages: List[Any],
        tools: List[Any],
    ) -> str:
        """
        Send a request to the LLM with MCP tools.

        Args:
            instructions: The user's instructions for the task.
            messages: List of messages to include in the request.
            tools: List of tools to use for the task.

        Returns:
            The response string from the LLM.
        """
        pass

    @abstractmethod
    def close(self):
        """
        Free the LLM API resources.
        """
        pass
