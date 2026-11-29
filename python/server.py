"""
Asynchronous JSONL server.

Reads one JSON request per line from stdin and writes one JSON response
per line to stdout. All stdout writes are serialized by a single queue worker.
"""

import asyncio
import json
import sys
from collections.abc import Callable, Coroutine
from typing import TextIO

import config

from assistant.assistant import CodeAssistant
from assistant.providers import base, llm_use, llm_pick

from utils.logger import (
    log_stop,
    log_request,
    log_response
)
from response import *

class Server:
    """
    Server processing JSONL requests. and serialize responses to stdout.

    All requests are handled by coroutines and responses to stdout are also concurrent.

    Attributes
    ---------- 
    stream_in : TextIO
        Input stream file, from which the server read it's requests
    stream_out : TextIO
        Output stream file, to which the server write it's requests's responses
    _running : bool
        Flag indicating if the server is running
    _methods : dict[str, AsyncHandler]
        Associates to each method it's actual concrete handler
    """

    _STOP = object() # special object indicating the end of the writer queue

    type AsyncHandler = Callable[
        [
            Server,
            dict[str, any]
        ],
        Coroutine[any, any, dict[str, any]]
    ]

    def __init__(self, 
                 stream_in: TextIO, stream_out: TextIO, 
                 provider=config.DEFAULT_PROVIDER_API, 
                 model=config.DEFAULT_MODEL, 
                 api_key=config.DEFAULT_API_KEY, 
                 base_url=config.DEFAULT_BASE_URL,
                 mcp_config_file=config.DEFAULT_MCP_CONFIG_FILE
    ) -> None:
        self.stream_in = stream_in
        self.stream_out = stream_out
        self._methods : dict[str, AsyncHandler] = {
            "ping": self.ping,
            "echo": self.echo,
            "stop": self.stop,
            "doc": self.doc,
            "refacto": self.refacto,
            "complete": self.complete,
            "chat": self.chat,
        }
        self._running = False
        self._write_queue: asyncio.Queue[dict[str, any] | object] = asyncio.Queue()
        self._worker: asyncio.Task[None] | None = None
        
        self.provider = provider
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        
        with open(mcp_config_file, "r") as file:
            self.mcp_config = json.load(file)

        self._assistant : CodeAssistant | None = None
        self._assistant_lock= asyncio.Lock()

    async def _get_assistant(self):
        """Initialize the LLM lazily, only once per server instance."""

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
 
    def run(self) -> None:
        """Run the server"""
        asyncio.run(self.receive())

        log_stop()

    async def send(self, response: dict[str, any]) -> None:
        """Queue a response for the single stdout writer."""
        if self._worker is None:
            raise RuntimeError("The stdout writer is not running")

        if self._worker.done():
            self._worker.result()
            raise RuntimeError("The stdout writer is not running")

        await self._write_queue.put(response)

    @staticmethod
    def _write_line(stream_out: TextIO, line: str) -> None:
        """Write and flush one complete JSONL record."""
        stream_out.write(line + "\n")
        stream_out.flush()

    async def writer_worker(self) -> None:
        """Write queued responses sequentially."""
        while True:
            item = await self._write_queue.get()
            try:
                if item is self._STOP:
                    return

                response:Response = item
                line = str(response)

                # stdout writes can block; keep them off the event-loop thread.
                await asyncio.to_thread(self._write_line, self.stream_out, line)
            finally:
                self._write_queue.task_done()

    async def receive(self) -> None:
        """Read JSONL requests from the input stream file and enqueue their responses."""

        loop = asyncio.get_running_loop()
        reader = asyncio.StreamReader()
        protocol = asyncio.StreamReaderProtocol(reader)

        transport = None
        self._running = True
        self._worker = asyncio.create_task(
            self.writer_worker(),
            name="stdout-writer",
        )

        try:
            transport, _ = await loop.connect_read_pipe(
                lambda: protocol,
                self.stream_in,
            )

            while self._running:
                line = await reader.readline()
                if not line:  # EOF
                    break

                try:
                    request = json.loads(line.decode("utf-8"))
                    log_request(request)
                    response = await self.handle_request(request)
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    response = Response.error(
                        None,
                        f"Invalid JSON input: {exc}"
                    )
                log_response(response)
                await self.send(response)

        finally:
            if transport is not None:
                transport.close()

            # Finish writing all responses already accepted by send().
            if self._worker is not None and not self._worker.done():
                await self._write_queue.join()
                await self._write_queue.put(self._STOP)

            if self._worker is not None:
                await self._worker

    async def handle_request(self, request: any) -> dict[str, any]:
        """Validate and dispatch one request."""
        if not isinstance(request, dict):
            return {
                "id": None,
                "error": {"message": "Request must be a JSON object"},
            }

        request_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})

        try:
            if not isinstance(method, str) or not method:
                raise ValueError("'method' must be a non-empty string")

            if not isinstance(params, dict):
                raise ValueError("'params' must be a JSON object")

            result = await self.dispatch_method(method, params)
            response = Response.success(request_id, result)
        except Exception as exc:
            response = Response.error(
                request_id,
                f"{exc}"
            )
        return response

    async def dispatch_method(
        self,
        method: str,
        params: dict[str, any],
    ) -> dict[str, any]:
        """Dispatch a method by name."""
        try:
            method_proc:AsyncHandler = self._methods[method]
        except KeyError:
            raise ValueError(f"Unknown method: {method}") from None

        return await method_proc(params)

    async def ping(self, params: dict[str, any] | None = None) -> dict[str, any]:
        """Return a simple health-check response."""

        return {}

    async def echo(self, params: dict[str, any]) -> dict[str, any]:
        """Return the request parameters as response"""

        return params
    
    async def stop(self, params: dict[str, any]) -> dict[str, any]:
        """Stop the server."""
        self._running = False
        return {}

    @llm_use
    async def doc(self, params: dict[str, any]) -> dict[str, any]:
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
        code = params.get("code", "")
        language:str = params.get("language", "")

        result = await self._assistant.refactor_code(
            code,
            language,
        )

        return {
            "text": result
        }
   
    @llm_use
    async def complete(self, params: dict[str, any]) -> dict[str, any]:
        prefix = params.get("prefix", "")
        suffix = params.get("suffix", "")
        language:str = params.get("language", "")
        
        result = await self._assistant.complete_code(
            prefix,
            suffix,
            language
        )

        return {
            "text": result
        }

    @llm_use
    async def chat(self, params: dict[str, any]) -> dict[str, any]:

        instruction:str = params.get("text", "")

        result = await self._assistant.execute(instruction)
        return {
            "text": result
        }

if __name__ == "__main__":
    provider = sys.argv[1] if len(sys.argv) > 1 else config.DEFAULT_PROVIDER_API
    model = sys.argv[2] if len(sys.argv) > 2 else config.DEFAULT_MODEL
    api_key = sys.argv[3] if len(sys.argv) > 3 else config.DEFAULT_API_KEY
    base_url = sys.argv[4] if len(sys.argv) > 4 else config.DEFAULT_BASE_URL
    config_fil = sys.argv[5] if len(sys.argv) > 5 else config.DEFAULT_MCP_CONFIG_FILE
    Server(
        stream_in=sys.stdin, 
        stream_out=sys.stdout,
        provider=provider,
        model=model,
        api_key=api_key,
        base_url=base_url
    ).run()
