import asyncio
import json 
from typing import Optional

from utils.logger import (
    log_stop,
    log_request,
    log_response
)

from transport import transport 

from enum import Enum

class ErrorCode(Enum):
    """
    JSON RPC 2.0 Error codes.

    Codes from -32000 to -32099 are 
    reserved for implementation-defined server-errors

    Other codes are available for application defined errors
    """
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603

    _messages = {
        PARSE_ERROR : "Parse error",
        INVALID_REQUEST : "Invalid Request",
        METHOD_NOT_FOUND : "Method not found",
        INVALID_PARAMS : "Invalid params",
        INTERNAL_ERROR : "Internal error"
    }

    @staticmethod
    def message(code : int):
        return _messages[code]


class JsonRPC:
    def __init__(self, stream_in, stream_out, callbacks):

        self.transport = transport.Transport(
            stream_in, 
            stream_out,
            {
                "on_message":self.receive
            }
        )
        self.callbacks = callbacks

    def run(self):
        asyncio.run(self.transport.receive())

    async def receive(self, line:str):
        response = None
        try:
            request = json.loads(line.decode("utf-8"))
            log_request(request)
            result : dict[str, any] = await self.callbacks[request["method"]](request["params"])
            response = self.forge_success(id = request["id"], result = result)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            response = forge_error(
                0, 
                ErrorCode.PARSE_ERROR, 
                ErrorCode.message(PARSE_ERROR)
            )

        raw : str = json.dumps(response)

        await self.transport.send(raw)

    def forge_success(self, id : int, result : dict[str, any]):
        return {
            "id":id, 
            "jsonrpc" : "2.0", 
            "result": result
        }
    
    def forge_error(self, 
                    id : int, 
                    code : int, 
                    message : str, 
                    data: Optional[dict[str, any]] = None
    ):
        packet = {
            "id":id,
            "jsonrpc" : "2.0",
            "error": {
                "code":code,
                "message":message,
            }
        }
        if data:
            packet["error"]["data"] = data

        return packet
