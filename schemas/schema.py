"""The allowed labels and the shape of tickets and answers, shared by the dataset and the graders."""
from typing import TypedDict

CATEGORIES = ("billing", "technical", "account", "feature_request", "other")
PRIORITIES = ("urgent", "high", "normal", "low")


class TriageOutput(TypedDict):
    """The JSON object the triage prompt must return."""

    category: str
    priority: str
    reply: str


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
