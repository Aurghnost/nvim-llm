
from functools import wraps
from typing import Any

def use_llm(func):
    @wraps(func)
    async def wrapper(self, params: dict[str, Any]):
        await self._get_assistant()
        return await func(self, params)
    return wrapper
