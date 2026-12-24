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

# Examples: v4 plus three new tickets with ideal outputs. Never copy tickets from the dataset here
V5_EXAMPLES = """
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

<examples>
These examples show the labels and the style of reply to aim for. Write each reply for the ticket
you are given, and do not reuse details from the examples.

<example>
<example_ticket>
not working properly today, can you sort it please
</example_ticket>
<ideal_output>
{"category": "other", "priority": "normal", "reply": "Hi there, I'm sorry something isn't working properly for you today. So that we can look into the right thing, could you tell us which page or feature you were using, what happened, and what you expected to happen instead? If you saw an error message, a screenshot would help too."}
</ideal_output>
</example>

<example>
<example_ticket>
I opened our weekly report and it lists projects and client names from a company I've never heard of. Can they see ours as well?
</example_ticket>
<ideal_output>
{"category": "technical", "priority": "urgent", "reply": "Thank you for telling us about this. Seeing another company's projects and client names in your report is serious, and we are treating it as an urgent security issue. We will start investigating now, including whether your own information is visible to anyone else. We don't know the answer to that yet, and we will update you when we do. You don't need to do anything for us to begin, but your workspace name and a screenshot of the report would help us trace it faster."}
</ideal_output>
</example>

<example>
<example_ticket>
This month's invoice is for 14 seats. There are 9 of us and there have only ever been 9. Please refund the other five.
</example_ticket>
<ideal_output>
{"category": "billing", "priority": "high", "reply": "Hello, I'm sorry about the unexpected amount on this month's invoice. You've asked for a refund of the five extra seats, as you were billed for 14 and have only ever had 9 people. Our billing team will check the invoice against the seats on your account and reply to you about the refund. To help us find it quickly, please send us the invoice number and the email address on the account."}
</ideal_output>
</example>
</examples>

<ticket>
{ticket}
</ticket>
"""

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
