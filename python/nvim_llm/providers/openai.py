import asyncio

from nvim_llm.providers import base
from openai import AsyncOpenAI
from typing import Any

class OpenAILLM(base.BaseLLM):
    """
    Attributes
    ----------
    client : AsyncOpenAI
        Client to an OpenAI API using an asynchronous API
    """
    def __init__(self, model:str, api_key:str = "no-key-required", base_url=""):
        super().__init__(model, api_key, base_url)
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url="http://127.0.0.1:9931/v1"
        )
    async def request(self, instructions: str, content: str) -> str:
        """
        Send a request through an asynchronous OpenAI API and returns the result.
        """

        response = self.client.responses.create(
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
