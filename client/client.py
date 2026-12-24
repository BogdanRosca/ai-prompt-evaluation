from anthropic import Anthropic
from anthropic.types import MessageParam
from dotenv import load_dotenv


load_dotenv()


PROMPT_MODEL = "claude-haiku-5-5"
GRADER_MODEL = "claude-sonnet-5-6"


class ClaudeClient:
    def __init__(self, model: str = PROMPT_MODEL, max_tokens: int = 8000) -> None:
        self.model = model
        self.max_tokens = max_tokens
        self.client = Anthropic()

    @staticmethod
    def add_user_message(messages: list[MessageParam], text: str) -> None:
        messages.append({"role": "user", "content": text})

    @staticmethod
    def add_assistant_message(messages: list[MessageParam], text: str) -> None:
        messages.append({"role": "assistant", "content": text})

    def chat(self, messages: list[MessageParam]) -> str:
        """Send the conversation and return Claude's text.

        Raises an error if the answer is incomplete, so it's never graded as a bad answer.
        """
        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=messages,
        )
        if message.stop_reason != "end_turn":
            raise RuntimeError(f"{self.model} didn't finish its answer (stop_reason: {message.stop_reason})")

        return "".join(block.text for block in message.content if block.type == "text")
