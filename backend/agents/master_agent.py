import re
from typing import List, Tuple

from .customer_insights_agent import get_customer_profile
from .sales_agent import SalesAgent
from .verification_agent import VerificationAgent
from .underwriting_agent import UnderwritingAgent
from .sanction_letter_agent import SanctionLetterAgent


class MasterAgent:
    def __init__(self):
        self.sales = SalesAgent()
        self.verification = VerificationAgent()
        self.underwriting = UnderwritingAgent()
        self.sanction = SanctionLetterAgent()

    async def handle_message(self, user_id: str, message: str) -> Tuple[dict, List]:
        """Simple orchestration: return assistant messages and optional background calls.

        Response shape: {"messages": [{"role":"assistant","text":"..."}, ...]}
        """
        profile = get_customer_profile(user_id or "default")

        messages = []

        # Greeting / acknowledgement
        messages.append({"role": "assistant", "text": f"Hi {profile.get('name')}, how can I help you today?"})

        # Try to extract an amount from the user's message
        amt = None
        if message:
            m = re.search(r"(\d[\d,]*)", message.replace('₹', '').replace('Rs', '').replace('rs', ''))
            if m:
                try:
                    amt = int(m.group(1).replace(',', ''))
                except Exception:
                    amt = None

        if amt:
            offers = self.sales.generate_offers(profile, amt)
            messages.append({"role": "assistant", "text": f"I found {len(offers)} loan options for ₹{amt:,}:"})
            for o in offers:
                messages.append({"role": "assistant", "text": f"{o.get('tenure_months')} months @ {o.get('rate_annual')}% — EMI ₹{int(o.get('emi'))}"})

            # Run a quick underwriting evaluation (synchronous minimal call)
            uw = self.underwriting.evaluate(profile, amt)
            if uw.get("approved"):
                messages.append({"role": "assistant", "text": "Preliminary decision: APPROVED. We'll send a sanction letter once documentation is complete."})
                # generate sanction letter path (fast, local)
                path = self.sanction.generate_sanction_letter(profile, amt, uw.get("tenure_months"), uw.get("emi_monthly"))
                messages.append({"role": "assistant", "text": f"You can download a provisional sanction letter here: {path}"})
            else:
                messages.append({"role": "assistant", "text": "Preliminary decision: Not approved automatically. We'll request manual review."})

        else:
            messages.append({"role": "assistant", "text": "If you're looking for a personal loan, tell me the amount (e.g. 250000)."})

        response = {"messages": messages}
        # No background tasks for this simple demo
        return response, []
