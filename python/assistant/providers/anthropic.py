import asyncio

from assistant.providers import base
from anthropic import AsyncAnthropic
from typing import Any

class AnthropicLLM(base.BaseLLM):
    """
    Attributes
    ----------
    client : AsyncAnthropic
        Client to an Anthropic API using an asynchronous API
    """
    def __init__(self, model:str, api_key:str = "no-key-required", base_url=""):
        super().__init__(model, api_key, base_url)
        self.client = AsyncAnthropic(
            api_key=self.api_key,
            base_url="http://127.0.0.1:9931/v1"
        )
    async def request(self, instructions: str, content: str) -> str:
        """
        Send a request trough an asynchronous Anthropic API and returns the result.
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
    
    def close(self):
        self.client.close()


if __name__ == "__main__":
    pass
