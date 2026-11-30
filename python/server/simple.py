"""Asynchronous JSONL server.

Reads one JSON request per line from stdin and writes one JSON response
per line to stdout. All stdout writes are serialized by a single queue worker.
"""

import asyncio
from collections.abc import Callable, Coroutine
from typing import Optional, TextIO

import config

from llm_providers import base, llm_use, llm_pick

from utils.logger import (
    log_stop,
    log_request,
    log_response
)

from server import Server

class SimpleServer(Server):
    """
    Note
    ----

    All methods using a LLM are decorated with @llm_use
    to Initialize the LLM connection lazily the first time
    a such decorated method is called
    """

    def __init__(
        self, 
        stream_in: TextIO, stream_out: TextIO, 
        provider=config.DEFAULT_PROVIDER_API, 
        model=config.DEFAULT_MODEL, 
        api_key=config.DEFAULT_API_KEY, 
        base_url=config.DEFAULT_BASE_URL,
        mcp_config_file=config.DEFAULT_MCP_CONFIG_FILE
    ) -> None:
        methods_handlers: dict[str, AsyncHandler] = {
            "initialize": self.initialize,
            "ping": self.empty,
            "echo": self.echo,
            "stop": self.stop,
            "doc": self.doc,
            "refacto": self.refacto,
            "complete": self.complete,
            "prompt": self.prompt,
        }

        super().__init__(
            stream_in, stream_out, 
            provider, model, api_key, base_url, mcp_config_file,
            methods_handlers
        )


    async def initialize(self, params:dict[str, any] | None = None) -> dict[str, any]:
        return {"text":"ok"}

    async def echo(self, params: dict[str, any]) -> dict[str, any]:
        """
        Return the request parameters as response.

        Parameters
        ----------
        params : dict[str, any]
            Request parameters

        Returns
        -------
        dict[str, any]
            Same as the input parameters
        """
        return params

    async def stop(self, _: dict[str, any]) -> dict[str, any]:
        """
        Stop the server.

        Returns
        -------
        dict[str, any]
            Stop response
        """
        self._running = False
        return {}

    @llm_use
    async def doc(self, params: dict[str, any]) -> dict[str, any]:
        """
        Document code with specified language and style.

        Parameters
        ----------
        params : dict[str, any]
            Code, language, and style parameters

        Returns
        -------
        dict[str, any]
            Documented code
        """
        log_request(params)
        code = params.get("code", "")
        language = params.get("language", "python")
        style = params.get("style", "google")

        result = await self._assistant.document_code(
            code,
            language,
            style
        )

        return {
            "text": result
        }

    @llm_use
    async def refacto(self, params: dict[str, any]) -> dict[str, any]:
        """
        Refactor code with specified language.

        Parameters
        ----------
        params : dict[str, any]
            Code and language parameters

        Returns
        -------
        dict[str, any]
            Refactored code
        """
        code = params.get("code", "")
        language: str = params.get("language", "")

        result = await self._assistant.refactor_code(
            code,
            language
        )

        return {
            "text": result
        }

    @llm_use
    async def complete(self, params: dict[str, any]) -> dict[str, any]:
        """
        Complete code with prefix and suffix.

        Parameters
        ----------
        params : dict[str, any]
            Prefix, suffix, and language parameters

        Returns
        -------
        dict[str, any]
            Completed code
        """
        prefix = params.get("prefix", "")
        suffix = params.get("suffix", "")
        language: str = params.get("language", "")

        result = await self._assistant.complete_code(
            prefix,
            suffix,
            language
        )

        return {
            "text": result
        }

    @llm_use
    async def prompt(self, params: dict[str, any]) -> dict[str, any]:
        """
        Execute a text instruction.

        Parameters
        ----------
        params : dict[str, any]
            Text instruction

        Returns
        -------
        dict[str, any]
            Result of the execution
        """
        instruction: str = params.get("text", "")

        result = await self._assistant.execute(instruction)
        return {
            "text": result
        }

