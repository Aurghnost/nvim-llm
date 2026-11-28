import os
from nvim_llm.providers import base 
from nvim_llm import format

class CodeAssistant:
    """
    Programming assistant using an AI API.

    Three possible operations:
      - complete_code : code completion from cursor
      - refactor_code : refactor some existing code
      - document_code : document some existing code
    """

    def __init__(self,
        llm: base.BaseLLM,
    ):
        self.llm = llm

    async def complete_code(
        self,
        prefix: str,
        suffix: str = "",
        language: str = "python",
    ) -> str:
        """
        Complete code at cursor position

        prefix : code before the cursor
        suffix : code next to the cursor

        Return only the text to insert
        """
        content = format.load_format(
            "prompt_complete_content.txt",
            prefix,
            suffix
        )

        instructions = format.load_format(
            "prompt_complete_instructions.txt",
            language=language
        )
        return await self.llm.request(instructions, content)

    async def refactor_code(
        self,
        code: str,
        language: str = "python",
        instructions_user: str = "",
    ) -> str:
        """
        Return the refactored given code
        """

        content = format.load_format(
            "refacto_content.txt",
            code=code
        )

        instructions = format.load_format(
            "refacto_instructions.txt",
            language=language
        )
        return await self.llm.request(instructions, content)

    async def document_code(
        self,
        code: str,
        language: str = "python",
        style: str = "google",
    ) -> str:
        """
        Return the complete code with its documentation.
        """

        content = format.load_format(
            "document_content.txt",
            code=code
        )

        instructions = format.load_format(
            "document_instructions.txt",
            language=language,
            style=style
        )

        return await self.llm.request(instructions, content)

    async def close(self):
        """Free the HTTP ressources"""
        await self.llm.close()
