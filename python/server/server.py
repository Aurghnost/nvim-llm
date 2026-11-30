from abc import ABC, abstractmethod
import asyncio
from collections.abc import Callable, Coroutine
from typing import Optional, TextIO

import json
from transport import (
    transport,
    jsonrpc2
)
import config
from assistant import CodeAssistant

from llm_providers import base, llm_use, llm_pick

class Server(ABC):
    """
    Asynchronous JSONL server handling requests and responses.

    Processes JSONL input from stdin and outputs JSON responses to stdout.
    Responses are serialized by a single queue worker to ensure concurrency.

    Attributes
    ----------
    stream_in : TextIO
        Input stream file, from which the server reads requests
    stream_out : TextIO
        Output stream file, to which the server writes responses
    _running : bool
        Flag indicating if the server is running
    _methods : dict[str, AsyncHandler]
        Associates to each method its actual handler
    _write_queue : asyncio.Queue
        Queue for serializing responses to stdout
    _worker : asyncio.Task[None]
        Task for writing responses to stdout
    """
    type AsyncHandler = Callable[
        [
            Server,
            dict[str, any]
        ],
        Coroutine[any, any, dict[str, any]]
    ]
    def __init__(
        self, 
        stream_in: TextIO, stream_out: TextIO, 
        provider=config.DEFAULT_PROVIDER_API, 
        model=config.DEFAULT_MODEL, 
        api_key=config.DEFAULT_API_KEY, 
        base_url=config.DEFAULT_BASE_URL,
        mcp_config_file=config.DEFAULT_MCP_CONFIG_FILE,
        methods_handlers={}
    ) -> None:
        """
        Initialize the server with input and output streams.

        Parameters
        ----------
        stream_in : TextIO
            Input stream for JSONL requests
        stream_out : TextIO
            Output stream for JSON responses
        provider : str, optional
            Provider API for LLM (default: config.DEFAULT_PROVIDER_API)
        model : str, optional
            Model name for LLM (default: config.DEFAULT_MODEL)
        api_key : str, optional
            API key for LLM (default: config.DEFAULT_API_KEY)
        base_url : str, optional
            Base URL for LLM (default: config.DEFAULT_BASE_URL)
        mcp_config_file : str, optional
            Path to MCP configuration file (default: config.DEFAULT_MCP_CONFIG_FILE)
        """ 
        self.rpc = jsonrpc2.JsonRPC(
            stream_in, stream_out,
            methods_handlers
        )
        self.provider = provider
        self.model = model
        self.api_key = api_key
        self.base_url = base_url

        with open(mcp_config_file, "r") as file:
            self.mcp_config = json.load(file)

        self._assistant: CodeAssistant | None = None
        self._assistant_lock = asyncio.Lock()

    async def _get_assistant(self) -> CodeAssistant:
        """
        Initialize the LLM lazily, only once per server instance.

        Returns
        -------
        CodeAssistant
            Initialized LLM assistant
        """
        if self._assistant is None:
            async with self._assistant_lock:
                if self._assistant is None:
                    self._assistant = CodeAssistant(
                        llm_pick(
                            self.provider, 
                            self.model, 
                            self.api_key, 
                            self.base_url
                        ),
                        mcp_config=self.mcp_config
                    )
        return self._assistant

    def run(self) -> None:
        """
        Start the server.
        """
        self.rpc.run()

        log_stop()
    
    async def empty(self, _: dict[str, any] | None = None) -> dict[str, any]:
        """
        Do nothing, only useful for Health-check

        Returns
        -------
        dict[str, any]
            Health-check response
        """
        return {}
