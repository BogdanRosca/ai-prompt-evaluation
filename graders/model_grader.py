"""Uses LLM to grade the quality of the reply."""
from pathlib import Path

from anthropic.types import MessageParam

from client.client import ClaudeClient
from client.parsing import parse_json_answer
from graders.code_grader import CodeGrader
from schemas.results import ModelGrade
from schemas.schema import TestCase

PROMPT_FILE = Path(__file__).parent / "grading_prompt.txt"


class ModelGrader:
    def __init__(self, claude: ClaudeClient) -> None:
        self.claude = claude

    def grade(self, test_case: TestCase, output: str) -> ModelGrade:
        """Ask Claude to score the reply from 1 to 10."""
        messages: list[MessageParam] = []
        self.claude.add_user_message(messages, self._build_prompt(test_case, output))
        return self._parse(self.claude.chat(messages))

    @staticmethod
    def _get_reply(output: str) -> str:
        """Return the reply field, or the whole output if there isn't one (as with v1)."""
        data = CodeGrader.parse_output(output)
        reply = data.get("reply") if data is not None else None
        return reply if isinstance(reply, str) else output

    def _build_prompt(self, test_case: TestCase, output: str) -> str:
        template = PROMPT_FILE.read_text(encoding="utf-8")
        # The reply goes in last, so a placeholder written inside it is never filled in
        return (
            template.replace("{ticket}", test_case["ticket"])
            .replace("{reply_criteria}", test_case["reply_criteria"])
            .replace("{reply}", self._get_reply(output))
        )

    @staticmethod
    def _parse(answer: str) -> ModelGrade:
        """Turn Claude's answer into a grade, and check its keys and score."""
        grade = parse_json_answer(answer)
        if not isinstance(grade, dict) or set(grade) != set(ModelGrade.__annotations__):
            raise ValueError(f"The grade doesn't have the expected keys: {answer}")
        # type() rather than isinstance(), because True counts as an int
        if type(grade["score"]) is not int or not 1 <= grade["score"] <= 10:
            raise ValueError(f"The score isn't a whole number from 1 to 10: {grade['score']}")
        return {
            "strengths": grade["strengths"],
            "weaknesses": grade["weaknesses"],
            "justification": grade["justification"],
            "score": grade["score"],
        }
