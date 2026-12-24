from anthropic.types import MessageParam

from client import ClaudeClient


def ask(claude: ClaudeClient, messages: list[MessageParam], question: str) -> str:
    """Send a question with the conversation so far, and add the answer to it."""
    claude.add_user_message(messages, question)
    answer = claude.chat(messages)
    claude.add_assistant_message(messages, answer)

    print(f"User: {question}\nClaude: {answer}\n")
    return answer


if __name__ == "__main__":
    claude = ClaudeClient()
    messages: list[MessageParam] = []

    ask(claude, messages, "Hi, I'm Dana. My support ticket number is 4827. Reply in one short sentence.")

    ask(claude, messages, "What are my name and ticket number?")
