"""Prompt evolution after applying each technique. Keep old versions so you can compare."""
from typing import Optional

V1_BASELINE = "Look at this support ticket and tell me what to do: {ticket}"

# Clear and direct: starts with an action verb, and names the task and the output
V2_CLEAR = """
Classify this customer support ticket and write the reply to send to the customer.

Respond with only a JSON object with the keys "category", "priority" and "reply": no explanation
and no Markdown code fences.

Ticket: {ticket}
"""

# TODO v3, specific: v2 plus allowed values, priority rules and reply guidelines.
V3_SPECIFIC = None

# TODO v4, XML tags: v3 with the ticket and the rules wrapped in descriptive tags.
V4_XML = None

# TODO v5, examples: v4 plus 2-3 NEW example tickets with ideal outputs.
V5_EXAMPLES = None

PROMPTS: dict[str, Optional[str]] = {
    "v1": V1_BASELINE,
    "v2": V2_CLEAR,
    "v3": V3_SPECIFIC,
    "v4": V4_XML,
    "v5": V5_EXAMPLES,
}


def render(version: str, ticket: str) -> str:
    """Fill in {ticket}. Uses replace, not an f-string or .format(), so you can
    write normal JSON braces in your prompts."""
    template = PROMPTS[version]
    if template is None:
        raise ValueError(f"Prompt {version} isn't written yet: see prompts.py")
    return template.replace("{ticket}", ticket)
