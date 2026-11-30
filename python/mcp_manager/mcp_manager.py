import json
from contextlib import AsyncExitStack
from typing import Any, Dict, List, Optional, Union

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
        env: Optional[Dict[str, str]] = None,
    ) -> None:
        """Initialize an MCPManager instance.

        Args:
            command: The command to execute for the MCP server.
            args: The arguments to pass to the MCP server.
            env: The environment variables to set for the MCP server.
        """
        self.command = command
        self.args = args
        self.env = env

        self.session: Optional[ClientSession] = None
        self.exit_stack: AsyncExitStack = AsyncExitStack()
        self._tools: Dict[str, Dict[str, Any]] = {}

    async def start(self) -> None:
        """Start the MCP server and initialize the session.

        This method sets up the server and initializes the client session.
        """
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

    async def refresh_tools(self) -> None:
        """Refresh the list of available MCP tools.

        This method ensures that the _tools dictionary is updated with the
        available tools from the MCP server, filtering to only those in
        ALLOWED_TOOLS.
        """
        if self.session is None:
            raise RuntimeError("MCP server is not started")

        result = await self.session.list_tools()

        self._tools = {
            tool.name: tool
            for tool in result.tools
            if tool.name in ALLOWED_TOOLS
        }

    def get_tools(self) -> List[Dict[str, Any]]:
        """Convert MCP tools into OpenAI function definitions.

        Returns:
            A list of dictionaries, each representing a tool with:
            - 'type': 'function'
            - 'name': tool name
            - 'description': tool description or name
            - 'parameters': input schema
            - 'strict': False (optional)
        """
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

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> str:
        """Execute an MCP tool with the given arguments.

        Args:
            name: The name of the tool to execute.
            arguments: The arguments to pass to the tool.

        Returns:
            A string containing the result of the tool execution or "Operation completed."

        Raises:
            ValueError: If the tool is not found.
            RuntimeError: If the MCP server is not started.
        """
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

    async def close(self) -> None:
        """Stop the MCP server and release resources.

        This method closes the exit stack and releases the session.
        """
        await self.exit_stack.aclose()
        self.session = None
        self._tools.clear()
