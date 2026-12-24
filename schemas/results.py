"""The shape of the evaluation results, shared by the runner and the report."""
from typing import TypedDict

from graders.code_grader import CodeGrade
from graders.model_grader import ModelGrade
from schemas.schema import TestCase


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
