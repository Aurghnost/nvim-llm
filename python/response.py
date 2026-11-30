from enum import Enum
from typing import Optional
import json

class ResponseStatus(Enum):
    """Enum to represent status codes."""
    OK = "ok"
    ERROR = "error"

class Response:
    """Represents a JSON response sent by the server."""
    
    def __init__(
        self,
        request_id: str,
        status: ResponseStatus,
        result: dict[str, any] | None = None,
    ) -> None:
        """Initialize a response with a request ID, status, and result."""
        self.id = request_id
        self.status = status
        self.result = result if result is not None else {}
    
    def to_dict(self) -> dict[str, any]:
        """Return the response as a dictionary."""
        return {
            "id": self.id,
            "status": self.status.value,
            "result": self.result,
        }
    
    def to_json(self) -> str:
        """Serialize the response to JSON."""
        return json.dumps(self.to_dict())
    
    def to_jsonl(self) -> str:
        """Serialize the response as a JSONL message."""
        return self.to_json() + "\n"
    
    def __str__(self) -> str:
        """Return the response as a JSONL string."""
        return self.to_jsonl()
    
    @classmethod
    def success(
        cls,
        request_id: str,
        result: dict[str, any] | None = None,
    ) -> "Response":
        """Create a successful response with OK status."""
        return cls(request_id, ResponseStatus.OK, result)
    
    @classmethod
    def error(
        cls,
        request_id: str,
        message: str,
        details: dict[str, any] | None = None,
    ) -> "Response":
        """Create an error response with ERROR status."""
        result = {"message": message}
        if details:
            result["details"] = details
        else:
            result["details"] = {}
        return cls(request_id, ResponseStatus.ERROR, result)
