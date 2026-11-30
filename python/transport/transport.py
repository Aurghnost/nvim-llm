import asyncio
import json 
from typing import Optional, TextIO, Callable

from utils.logger import (
    log_stop,
    log_request,
    log_response
)

class Transport:

    _STOP = object()  # Special object indicating the end of the writer queue

    def __init__(self, 
                 stream_in : TextIO, 
                 stream_out : TextIO, 
                 callbacks : dict[str, Callable]
    ):
        self.stream_in : TextIO = stream_in
        self.stream_out : TextIO = stream_out

        self.callbacks = callbacks
        
        self._running = False
        self._write_queue: asyncio.Queue[dict[str, any] | object] = asyncio.Queue()
        self._worker: asyncio.Task[None] | None = None

    async def send(self, response: dict[str, any]) -> None:
        """
        Queue a response for the single stdout writer.

        Parameters
        ----------
        response : dict[str, any]
            JSON response to be sent to stdout
        """
        if self._worker is None:
            raise RuntimeError("The stdout writer is not running")

        if self._worker.done():
            self._worker.result()
            raise RuntimeError("The stdout writer is not running")

        log_response(response)
        await self._write_queue.put(response)

    @staticmethod
    def _write_line(stream_out: TextIO, line: str) -> None:
        """
        Write and flush one complete JSONL record.

        Parameters
        ----------
        stream_out : TextIO
            Output stream for JSONL records
        line : str
            JSONL line to write
        """
        stream_out.write(line + "\n")
        stream_out.flush()

    async def writer_worker(self) -> None:
        """
        Write queued responses sequentially.

        This worker handles the serialization of responses to stdout.
        """
        while True:
            item = await self._write_queue.get()
            try:
                if item is self._STOP:
                    return

                # stdout writes can block; keep them off the event-loop thread.
                await asyncio.to_thread(self._write_line, self.stream_out, item)
            finally:
                self._write_queue.task_done()

    async def receive(self) -> None:
        """
        Read JSONL requests from the input stream and enqueue their responses.
        """
        loop = asyncio.get_running_loop()
        reader = asyncio.StreamReader()
        protocol = asyncio.StreamReaderProtocol(reader)

        transport, _ = await loop.connect_read_pipe(
            lambda: protocol,
            self.stream_in
        )

        self._running = True
        self._worker = asyncio.create_task(
            self.writer_worker(),
            name="stdout-writer",
        )

        try:
            while self._running:
                line = await reader.readline()
                if not line:  # EOF
                    break

                await self.callbacks["on_message"](line)
        finally:
            if transport is not None:
                transport.close()

            # Finish writing all responses already accepted by send().
            if self._worker is not None and not self._worker.done():
                await self._write_queue.join()
                await self._write_queue.put(self._STOP)

            if self._worker is not None:
                await self._worker
