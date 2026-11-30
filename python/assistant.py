import json
from pathlib import Path
import hashlib

from utils import format
from mcp_manager.mcp_manager import MCPManager

class CodeAssistant:
    """
    Programming assistant using an AI API and MCP.

    Operations:
      - complete_code
      - refactor_code
      - document_code
      - execute: general-purpose MCP agent
    """

    def __init__(
        self,
        llm,
        mcp_config: dict[str, any] = {},
    ):
        """Initialize the CodeAssistant with LLM and MCP configuration.

        Args:
            llm : providers.base.BaseLLM
                The language model instance.
            mcp_config: Configuration for the MCP manager. Contains:
                - command: MCP command to use.
                - args: Arguments for the MCP command.
                - env: Environment variables for the MCP command.
                - require_confirmation: Whether to require confirmation for operations.
                - max_tool_calls: Maximum number of tool calls allowed.
        """
        self.llm = llm

        self.mcp = MCPManager(
            command=mcp_config["command"],
            args=mcp_config["args"] or [],
            env=mcp_config["env"],
        )

        self.require_confirmation = mcp_config["require_confirmation"]
        self.max_tool_calls = mcp_config["max_tool_calls"] or 15

        self._started = False
        self._history = []

        self.system_prompt = format.load_format("mcp_system.txt", PROJECT_DIR = mcp_config["working_directory"])

        self.tools = []

    async def start(self):
        """Initialize the MCP server."""
        if self._started:
            return

        await self.mcp.start()
        self._started = True

        self.tools = self.mcp.get_tools()

    async def execute(self, user_input: str) -> str:
        """
        Execute a user request using the LLM and MCP tools.

        Args:
            user_input: The input from the user.

        Returns:
            The response text from the LLM after processing.

        Raises:
            RuntimeError: If the MCP is not started before execution.
        """
        if not self._started:
            await self.start()

        input_list = [{"role": "user", "content": user_input}]

        response = await self.llm.agent_request(
            instructions=self.system_prompt,
            messages=input_list,
            tools=self.tools,
        )

        input_list += response.output

        for item in response.output:
            if item.type == "function_call":
                arguments = json.loads(item.arguments)

                result = await self.mcp.call_tool(
                    item.name,
                    arguments,
                )

                input_list.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": result,
                    }
                )

        response = await self.llm.agent_request(
            instructions="",
            tools=self.tools,
            messages=input_list,
        )

        return response.output_text

    @staticmethod
    def _is_write_operation(name: str) -> bool:
        """
        Determine if an operation is a write operation.

        Args:
            name: The name of the operation.

        Returns:
            True if the operation is a write operation, False otherwise.
        """
        write_operations = {
            "write_file",
            "edit_file",
            "create_directory",
            "move_file",
        }

        return name in write_operations

    @staticmethod
    def _confirm(name: str, arguments: dict) -> bool:
        """
        Confirm an MCP operation with user input.

        Args:
            name: The name of the operation.
            arguments: The arguments for the operation.

        Returns:
            True if the user confirms the operation, False otherwise.
        """
        print(f"\nMCP operation: {name}")
        print(json.dumps(
            arguments,
            indent=2,
            ensure_ascii=False,
        ))

        answer = input("Confirm operation? [y/N]: ")

        return answer.lower().strip() == "y"

    # --------------------------------------------------
    # Existing operations
    # --------------------------------------------------

    async def complete_code(
        self,
        prefix: str,
        suffix: str = "",
        language: str = "python",
    ) -> str:
        """
        Generate code based on a prefix and suffix.

        Args:
            prefix: The prefix text for the code.
            suffix: The suffix text for the code.
            language: The programming language for the code.

        Returns:
            The generated code string.
        """
        content = format.load_format(
            "complete_content.txt",
            prefix,
            suffix,
        )

        instructions = format.load_format(
            "complete_instructions.txt",
            language=language,
        )

        return await self.llm.request(
            instructions,
            content,
        )

    async def refactor_code(
        self,
        code: str,
        language: str = "python",
        instructions_user: str = "",
    ) -> str:
        """
        Refactor code using the LLM and MCP tools.

        Args:
            code: The code to refactor.
            language: The programming language for the code.
            instructions_user: User-specific instructions for refactoring.

        Returns:
            The refactored code string.
        """
        content = format.load_format(
            "refacto_content.txt",
            code=code,
        )

        instructions = format.load_format(
            "refacto_instructions.txt",
            language=language,
        )

        if instructions_user:
            instructions += "\n\nUser requirements:\n"
            instructions += instructions_user

        return await self.llm.request(
            instructions,
            content,
        )

    async def document_code(
        self,
        code: str,
        language: str = "python",
        style: str = "google",
    ) -> str:
        """
        Document code using the LLM and MCP tools.

        Args:
            code: The code to document.
            language: The programming language for the code.
            style: The documentation style (e.g., "google").

        Returns:
            The documented code string.
        """
        content = format.load_format(
            "document_content.txt",
            code=code,
        )

        instructions = format.load_format(
            "document_instructions.txt",
            language=language,
            style=style,
        )

        return await self.llm.request(
            instructions,
            content,
        )

    async def close(self):
        """Release MCP and LLM resources."""
        if self._started:
            await self.mcp.close()
            self._started = False

        self.llm.close()
