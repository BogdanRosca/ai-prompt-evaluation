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

# Specific: v2 plus the allowed values, the labelling rules and reply guidelines
V3_SPECIFIC = """
Classify this customer support ticket and write the reply to send to the customer.

Respond with only a JSON object with the keys "category", "priority" and "reply": no explanation
and no Markdown code fences.

"category" is exactly one of these lowercase values:
- billing: charges, invoices, refunds, plan changes, prices
- technical: something in the product is broken, slow or missing
- account: login, passwords, user access, permissions
- feature_request: asks for something the product does not do
- other: anything else, including general questions and tickets too vague to sort

"priority" is exactly one of these lowercase values:
- urgent: the product is down for a whole team, data is lost, or there is a security issue
- high: a customer cannot do their work and has no workaround, or was charged incorrectly
- normal: a problem that has a workaround or does not stop the customer from working
- low: a question or an idea

When choosing the labels:
- If the ticket has two problems, label the higher-priority one
- Judge priority by what happened, not by the customer's tone or the priority they ask for

When writing the reply:
- Address every problem the customer mentions, in a tone that suits them
- Give one clear next step: what the customer should do or send, or what the team will look into
- Use only facts from the ticket. Do not invent causes, product features, refunds or deadlines
- Do not say that something has already been done, such as logging a bug, passing the ticket to
  another team or issuing a refund
- Make it ready to send, with no placeholders or notes to staff

Ticket: {ticket}
"""

# XML tags: the same rules as v3, with each part and the ticket in its own descriptive tag
V4_XML = """
Classify the customer support ticket in <ticket> and write the reply to send to the customer.

Respond with only a JSON object with the keys "category", "priority" and "reply": no explanation
and no Markdown code fences.

<categories>
"category" is exactly one of these lowercase values:
- billing: charges, invoices, refunds, plan changes, prices
- technical: something in the product is broken, slow or missing
- account: login, passwords, user access, permissions
- feature_request: asks for something the product does not do
- other: anything else, including general questions and tickets too vague to sort
</categories>

<priorities>
"priority" is exactly one of these lowercase values:
- urgent: the product is down for a whole team, data is lost, or there is a security issue
- high: a customer cannot do their work and has no workaround, or was charged incorrectly
- normal: a problem that has a workaround or does not stop the customer from working
- low: a question or an idea
</priorities>

<labelling_rules>
- If the ticket has two problems, label the higher-priority one
- Judge priority by what happened, not by the customer's tone or the priority they ask for
</labelling_rules>

<reply_guidelines>
- Address every problem the customer mentions, in a tone that suits them
- Give one clear next step: what the customer should do or send, or what the team will look into
- Use only facts from the ticket. Do not invent causes, product features, refunds or deadlines
- Do not say that something has already been done, such as logging a bug, passing the ticket to
  another team or issuing a refund
- Make it ready to send, with no placeholders or notes to staff
</reply_guidelines>

<ticket>
{ticket}
</ticket>
"""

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
