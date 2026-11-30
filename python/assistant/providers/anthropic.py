import asyncio

from assistant.providers import base
from anthropic import AsyncAnthropic
from typing import Any, Optional

class AnthropicLLM(base.BaseLLM):
    """
    A class for interacting with the Anthropic API using an asynchronous client.
    
    Attributes
    ----------
    client : AsyncAnthropic
        An instance of the AsyncAnthropic client connected to the Anthropic API.
    """
    
    def __init__(self, model: str, api_key: Optional[str] = None, base_url: str = "") -> None:
        """
        Initialize the AnthropicLLM instance.
        
        Parameters:
            model (str): The model identifier to use (e.g., "claude-3-haiku").
            api_key (str, optional): The API key for authentication.
            base_url (str, optional): The base URL for the API. 
        """
        super().__init__(model, api_key, base_url)
        self.client = AsyncAnthropic(
            api_key=os.environ.get("ANTHROPIC_API_KEY") if api_key is None else api_key,
            base_url="http://127.0.0.1:9931/v1"
        )
    
    async def request(self, instructions: str, content: str) -> str:
        """
        Send a request to the Anthropic API and return the response.
        
        Parameters:
            instructions (str): The instructions to follow for the request.
            content (str): The content to include in the request.
        
        Returns:
            str: The response text from the Anthropic API.
        
        Raises:
            RuntimeError: If the API response is empty or contains only whitespace.
        """
        response = await self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=content,
        )
        
        result = response.output_text
        if not result or not result.strip():
            raise RuntimeError("Model returned an empty string")
        
        return result
    
    def close(self) -> None:
        """
        Close the API client connection.
        
        This method should be called when the client is no longer needed to release resources.
        """
        self.client.close()
