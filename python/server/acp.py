import asyncio
from collections.abc import Callable, Coroutine
from typing import Optional, TextIO

import config

from llm_providers import base, llm_use, llm_pick

from server import Server

class ACPServer(Server):

    def __init__(
        self, 
        stream_in: TextIO, stream_out: TextIO, 
        provider=config.DEFAULT_PROVIDER_API, 
        model=config.DEFAULT_MODEL, 
        api_key=config.DEFAULT_API_KEY, 
        base_url=config.DEFAULT_BASE_URL,
        mcp_config_file=config.DEFAULT_MCP_CONFIG_FILE
    ) -> None:
        self._methods: dict[str, AsyncHandler] = {
            "initialize": self.initialize,
            "auth/login": self.empty,
            "auth/logout": self.empty,
            "session/new": self.empty,
            "session/remuse": self.empty,
            "session/list": self.empty,
            "session/close": self.empty,
            "session/delete": self.empty,
            "session/prompt": self.empty,
            "session/cancel": self.empty,
            "session/set_config_option": self.empty,
            "session/request_permission": self.empty,
            "elicitation/create": self.empty,
            "elicitation/complete": self.empty,
            "$/cancel_request": self.empty,
        }

        self.rpc = jsonrpc2.JsonRPC(
            stream_in, stream_out,
            self._methods
        )

        self.provider = provider
        self.model = model
        self.api_key = api_key
        self.base_url = base_url

        with open(mcp_config_file, "r") as file:
            self.mcp_config = json.load(file)

        self._assistant: CodeAssistant | None = None
        self._assistant_lock = asyncio.Lock()

