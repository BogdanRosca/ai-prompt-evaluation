"""The allowed labels and the shape of a test case, shared by the dataset and the graders."""
from typing import TypedDict

CATEGORIES = ("billing", "technical", "account", "feature_request", "other")
PRIORITIES = ("urgent", "high", "normal", "low")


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
