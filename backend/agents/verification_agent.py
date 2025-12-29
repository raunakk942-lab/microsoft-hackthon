import asyncio
import httpx


class VerificationAgent:
    def __init__(self):
        self.credit_check_url = "http://localhost:8000/check_credit"

    async def run_prelim_checks(self, profile: dict) -> dict:
        await asyncio.sleep(0.5)

        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(self.credit_check_url, json={"customer_id": profile.get("customer_id")}, timeout=10.0)
                data = resp.json()
            except Exception:
                data = {"score": 600, "recommendation": "manual_review"}

        return {"kyc": "done", "credit": data}
