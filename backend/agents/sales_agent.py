import re
from typing import List, Dict, Optional
from ..utils import calculate_emi


class SalesAgent:
    def __init__(self):
        self.base_rates = {
            "Platinum": 9.5,
            "Gold": 10.5,
            "Silver": 12.0,
            "default": 13.5,
        }

    def extract_amount(self, message: str) -> Optional[int]:
        m = re.search(r"(\d[\d,]*)", message.replace('₹', '').replace('rs', ''), re.IGNORECASE)
        if m:
            amt = int(m.group(1).replace(',', ''))
            return amt
        return None

    def generate_offers(self, profile: dict, amount: int) -> List[Dict]:
        tier = profile.get("loyalty_tier", "default")
        rate = self.base_rates.get(tier, self.base_rates["default"]) 

        offers = []
        for months in (12, 36, 60):
            emi = calculate_emi(amount, rate, months)
            desc = f" over {months} months @ {rate}% p.a.  EMI: /month"
            offers.append({"tenure_months": months, "rate_annual": rate, "emi": emi, "description": desc})

        if tier in ("Gold", "Platinum"):
            better_rate = rate - 0.5
            emi = calculate_emi(amount, better_rate, 36)
            offers.append({"tenure_months": 36, "rate_annual": better_rate, "emi": emi, "description": f"Special for {tier} customers:  over 36 months @ {better_rate}%  EMI: /month"})

        return offers
