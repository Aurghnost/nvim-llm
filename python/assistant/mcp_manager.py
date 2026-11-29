import json
from contextlib import AsyncExitStack
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ALLOWED_TOOLS = {
    "list_directory",
    "directory_tree",
    "read_file",
    "read_multiple_files",
    "get_file_info",
    "search_files",
    "write_file",
    "edit_file",
    "create_directory",
    "move_file",
}

class MCPManager:
    """Manages the lifecycle of a local MCP server."""

    def __init__(
        self,
        command: str,
        args: list[str],
        env: dict | None = None,
    ):
        self.command = command
        self.args = args
        self.env = env

        self.session: ClientSession | None = None
        self.exit_stack = AsyncExitStack()
        self._tools = {}

    async def start(self):
        """Start the MCP server and initialize the session."""

        server = StdioServerParameters(
            command=self.command,
            args=self.args,
            env=self.env,
        )

        read, write = await self.exit_stack.enter_async_context(
            stdio_client(server)
        )

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read, write)
        )

        await self.session.initialize()

        await self.refresh_tools()

    async def refresh_tools(self):

        if self.session is None:
            raise RuntimeError("MCP server is not started")

        result = await self.session.list_tools()

        self._tools = {
            tool.name: tool
            for tool in result.tools
            if tool.name in ALLOWED_TOOLS
        }

    def get_tools(self) -> list[dict]:
        """Convert MCP tools into OpenAI function definitions."""

        result = []

        for name, tool in self._tools.items():
            schema = tool.input_schema or {
                "type": "object",
                "properties": {},
            }

            result.append({
                "type": "function",
                "name": name,
                "description": tool.description or name,
                "parameters": schema,
                "strict": False,
            })

        return result

    async def call_tool(self, name, arguments):
        if self.session is None:
            raise RuntimeError("MCP server is not started")

        if name not in self._tools:
            raise ValueError(f"Unknown MCP tool: {name}")

        result = await self.session.call_tool(name, arguments)

        if result.is_error:
            raise RuntimeError(
                f"MCP tool execution failed: {name}"
            )

        contents = []

        for item in result.content or []:
            if hasattr(item, "text"):
                contents.append(item.text)

        return "\n".join(contents) or "Operation completed."

    async def close(self):
        """Stop the MCP server and release resources."""

        await self.exit_stack.aclose()
        self.session = None
        self._tools.clear()
