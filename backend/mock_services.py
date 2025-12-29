from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict

router = APIRouter()


@router.get("/customers/{customer_id}")
async def get_customer(customer_id: str):
    mock = {
        "user_123": {"customer_id": "user_123", "name": "Ananya Rao", "products": ["Savings Plus Account"], "tenure_years": 3, "loyalty_tier": "Gold"},
    }
    return mock.get(customer_id, {"customer_id": customer_id, "name": "Valued Customer", "products": ["Savings Account"], "tenure_years": 1, "loyalty_tier": "Silver"})


class CreditCheckRequest(BaseModel):
    customer_id: str


@router.post("/check_credit")
async def check_credit(req: CreditCheckRequest) -> Dict:
    if req.customer_id == "user_123":
        return {"score": 720, "recommendation": "approve"}
    return {"score": 620, "recommendation": "manual_review"}
