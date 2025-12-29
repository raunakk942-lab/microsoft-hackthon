from typing import Dict
from ..utils import calculate_emi


class UnderwritingAgent:
    def evaluate(self, profile: Dict, amount: int) -> Dict:
        income = profile.get("income_monthly", 3000)
        tenure_months = 36
        rate = 12.0
        emi = calculate_emi(amount, rate, tenure_months)

        credit_score = 680 if profile.get("loyalty_tier") in ("Gold", "Platinum") else 620

        approved = credit_score >= 650 and (emi < income * 0.5)

        return {"approved": approved, "reason": "score_ok" if approved else "low_score_or_dti", "tenure_months": tenure_months, "emi_monthly": emi}
