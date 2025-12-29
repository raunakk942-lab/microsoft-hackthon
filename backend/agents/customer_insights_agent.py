from typing import Dict

_CUSTOMERS = {
    "user_123": {
        "customer_id": "user_123",
        "name": "Ananya Rao",
        "products": ["Savings Plus Account"],
        "tenure_years": 3,
        "loyalty_tier": "Gold",
        "income_monthly": 7500,
        "existing_emis": 200,
    },
    "default": {
        "customer_id": "default",
        "name": "Valued Customer",
        "products": ["Savings Account"],
        "tenure_years": 1,
        "loyalty_tier": "Silver",
        "income_monthly": 4000,
        "existing_emis": 0,
    }
}


def get_customer_profile(customer_id: str) -> Dict:
    return _CUSTOMERS.get(customer_id, _CUSTOMERS["default"])
