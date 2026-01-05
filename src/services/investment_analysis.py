def classify_risk(volatility: float) -> str:
    if volatility < 0.05:
        return "low"
    elif volatility < 0.15:
        return "medium"
    return "high"


class InvestmentAnalyzer:
    def compare(self, investments, risk_preference=None):
        by_return = sorted(investments, key=lambda x: x["expected_return"], reverse=True)
        by_risk = sorted(investments, key=lambda x: x["volatility"])

        best_for_risk = None
        if risk_preference:
            candidates = [i for i in investments if i["risk_level"] == risk_preference]
            if candidates:
                best_for_risk = max(candidates, key=lambda x: x["expected_return"])

        return {
            "best_return": by_return[0],
            "lowest_risk": by_risk[0],
            "best_for_preference": best_for_risk,
            "all_options": investments,
            "note": "Past performance does not guarantee future results."
        }
