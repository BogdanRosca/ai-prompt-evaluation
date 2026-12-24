"""Checks on the output format, schema and lables.

| Check                                           | Points |
|-------------------------------------------------|--------|
| valid_json: the raw output parses as JSON       | 2      |
| valid_schema: exact keys, allowed values        | 2      |
| category_correct: matches expected_category     | 3      |
| priority_correct: matches expected_priority     | 3      |

"""
import json
from typing import Any, Optional, TypedDict

from schemas.schema import CATEGORIES, PRIORITIES, TestCase

OUTPUT_KEYS = {"category", "priority", "reply"}


class CodeGrade(TypedDict):
    score: int
    valid_json: bool
    valid_schema: bool
    category_correct: bool
    priority_correct: bool


class CodeGrader:
    def grade(self, test_case: TestCase, output: str) -> CodeGrade:
        """Score the output from 0 to 10 using the table above."""
        data = self.parse_output(output)
        if data is None:
            return {
                "score": 0,
                "valid_json": False,
                "valid_schema": False,
                "category_correct": False,
                "priority_correct": False,
            }

        valid_schema = self._has_valid_schema(data)
        # .get() because a key may be missing
        category_correct = data.get("category") == test_case["expected_category"]
        priority_correct = data.get("priority") == test_case["expected_priority"]

        score = 2  # valid JSON
        if valid_schema:
            score += 2
        if category_correct:
            score += 3
        if priority_correct:
            score += 3

        return {
            "score": score,
            "valid_json": True,
            "valid_schema": valid_schema,
            "category_correct": category_correct,
            "priority_correct": priority_correct,
        }

    @staticmethod
    def parse_output(output: str) -> Optional[dict[str, Any]]:
        """Return the parsed JSON object, or None if output isn't a JSON object.

        Code fences aren't stripped: a program reading this output would fail on them.
        """
        try:
            data = json.loads(output)
        except json.JSONDecodeError:
            return None
        return data if isinstance(data, dict) else None

    @staticmethod
    def _has_valid_schema(data: dict[str, Any]) -> bool:
        """Return True if data has exactly the expected keys and allowed values."""
        return (
            set(data) == OUTPUT_KEYS
            and data["category"] in CATEGORIES
            and data["priority"] in PRIORITIES
            and isinstance(data["reply"], str)
            and bool(data["reply"].strip())
        )
