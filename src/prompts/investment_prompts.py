def build_explain_prompt(comparison):
    return f"""
Explain the following investment comparison in simple language.

Best return:
{comparison["best_return"]}

Lowest risk:
{comparison["lowest_risk"]}

Rules:
- Do not recommend buying or selling
- Do not calculate new numbers
- Explain risk vs return trade-offs
- End with: Educational purposes only — not financial advice.
"""
