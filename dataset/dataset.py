"""Step 2: generate labelled tickets. Review the labels before you use them."""
import json
import re
from pathlib import Path
from typing import TypedDict

from anthropic.types import MessageParam

from client import GRADER_MODEL, ClaudeClient
from code_grader import CATEGORIES, PRIORITIES

DATASET_FILE = Path(__file__).parent / "dataset.json"
PROMPT_FILE = Path(__file__).parent / "tickets_prompt.txt"


class LabelledTicket(TypedDict):
    """What Claude returns for each ticket."""

    ticket: str
    expected_category: str
    expected_priority: str
    reply_criteria: str


class TestCase(LabelledTicket):
    """A row in dataset.json: a labelled ticket plus the fields set in code."""

    id: str
    split: str


class DatasetGenerator:
    def __init__(self, claude: ClaudeClient, output_file: Path = DATASET_FILE) -> None:
        self.claude = claude
        self.output_file = output_file

    def generate(self, num_tickets: int = 15) -> list[TestCase]:
        """Ask Claude for labelled tickets and save them, replacing the output file."""
        messages: list[MessageParam] = []
        self.claude.add_user_message(messages, self._build_prompt(num_tickets))
        tickets = self._parse(self.claude.chat(messages))

        test_cases = [
            self._to_test_case(number, ticket)
            for number, ticket in enumerate(tickets, start=1)
        ]
        self._save(test_cases)
        return test_cases

    @staticmethod
    def _build_prompt(num_tickets: int) -> str:
        template = PROMPT_FILE.read_text(encoding="utf-8")
        return template.replace("{num_tickets}", str(num_tickets))

    @staticmethod
    def _parse(answer: str) -> list[LabelledTicket]:
        """Turn Claude's answer into labelled tickets, and check the labels are allowed."""
        match = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", answer.strip(), re.DOTALL)
        if match:
            answer = match.group(1)

        tickets = json.loads(answer)
        if not isinstance(tickets, list):
            raise ValueError("Expected a JSON array")

        expected_keys = set(LabelledTicket.__annotations__)
        for number, ticket in enumerate(tickets, start=1):
            if not isinstance(ticket, dict) or set(ticket) != expected_keys:
                raise ValueError(f"Ticket {number} doesn't have the expected keys")
            if ticket["expected_category"] not in CATEGORIES:
                raise ValueError(f"Ticket {number} has an unknown category: {ticket['expected_category']}")
            if ticket["expected_priority"] not in PRIORITIES:
                raise ValueError(f"Ticket {number} has an unknown priority: {ticket['expected_priority']}")
        return tickets

    @staticmethod
    def _to_test_case(number: int, ticket: LabelledTicket) -> TestCase:
        return {
            "id": f"ticket-{number}",
            "split": "holdout" if number % 3 == 0 else "dev",  # 15 tickets: 10 dev, 5 holdout
            **ticket,
        }

    def _save(self, test_cases: list[TestCase]) -> None:
        with open(self.output_file, "w", encoding="utf-8") as f:
            json.dump(test_cases, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(test_cases)} tickets to {self.output_file}")


if __name__ == "__main__":
    DatasetGenerator(ClaudeClient(model=GRADER_MODEL, max_tokens=10000)).generate()
