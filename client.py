from typing import Any, Optional

from anthropic import Anthropic
from anthropic.types import MessageParam
from dotenv import load_dotenv


load_dotenv()


PROMPT_MODEL = "claude-haiku-5-5"
GRADER_MODEL = "claude-sonnet-5-6"


class ClaudeClient:
    def __init__(self, model: str = PROMPT_MODEL, max_tokens: int = 3000) -> None:
        self.model = model
        self.max_tokens = max_tokens
        self.client = Anthropic()

    @staticmethod
    def add_user_message(messages: list[MessageParam], text: str) -> None:
        messages.append({"role": "user", "content": text})

    @staticmethod
    def add_assistant_message(messages: list[MessageParam], text: str) -> None:
        messages.append({"role": "assistant", "content": text})

    def chat(self, messages: list[MessageParam], temperature: Optional[float] = None) -> str:
        params: dict[str, Any] = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "messages": messages,
        }

        if temperature:
            params["temperature"] = temperature

        message = self.client.messages.create(**params)
        return "".join(block.text for block in message.content if block.type == "text")
