import re

INVESTMENT_SYSTEM_RULES = """
You are a financial education assistant.
Do NOT give personalized investment advice.
Do NOT recommend buying or selling.
Do NOT guarantee profits.
Always explain risks.
Always include: Educational purposes only — not financial advice.
"""


FORBIDDEN = [
    r"guarantee",
    r"you should buy",
    r"buy now",
    r"sell now",
    r"risk-free"
]


def validate_llm_output(text: str):
    lower = text.lower()
    for pattern in FORBIDDEN:
        if re.search(pattern, lower):
            raise ValueError("Unsafe financial advice detected")

    if "not financial advice" not in lower:
        raise ValueError("Missing required disclaimer")
