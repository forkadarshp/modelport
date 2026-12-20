import anthropic

client = anthropic.Anthropic()
LABEL = {
    "name": "label",
    "description": "Record the ticket category.",
    "input_schema": {
        "type": "object",
        "properties": {"category": {"type": "string"}},
        "required": ["category"],
        "additionalProperties": False,
    },
}


def classify(ticket: str) -> str:
    reply = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=50,
        temperature=0.2,
        tools=[LABEL],
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": ticket}],
    )
    return reply.content[0].input["category"]


def draft_reply(ticket: str) -> str:
    reply = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4096,
        thinking={"type": "enabled", "budget_tokens": 2048},
        messages=[{"role": "user", "content": ticket}],
    )
    return next(b.text for b in reply.content if b.type == "text")
