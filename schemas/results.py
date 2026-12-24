"""The shape of the grades and results, shared by the graders, the runner and the report."""
from typing import TypedDict

from schemas.schema import TestCase


class CodeGrade(TypedDict):
    score: int
    valid_json: bool
    valid_schema: bool
    category_correct: bool
    priority_correct: bool


class ModelGrade(TypedDict):
    strengths: list[str]
    weaknesses: list[str]
    justification: str
    score: int


class Result(TypedDict):
    """One ticket's output and grades."""

    test_case: TestCase
    output: str
    code_grade: CodeGrade
    model_grade: ModelGrade
    score: float


class Summary(TypedDict):
    """Averages over all tickets. Scores are out of 10, accuracies from 0 to 1."""

    code_score: float
    model_score: float
    score: float
    category_accuracy: float
    priority_accuracy: float
