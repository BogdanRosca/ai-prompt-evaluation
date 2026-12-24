"""Reads JSON from answers where Claude was asked to respond with JSON only."""
import json
import re
from typing import Any


def parse_json_answer(answer: str) -> Any:
    """Parse the answer, removing a Markdown code fence if Claude adds one anyway."""
    match = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", answer.strip(), re.DOTALL)
    if match:
        answer = match.group(1)
    return json.loads(answer)
