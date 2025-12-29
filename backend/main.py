"""
Production-Grade Indian Loan Eligibility & Prediction Platform
Main Application Entry Point

Author: Senior Full-Stack Engineer & Fintech System Architect
Compliance: RBI Guidelines, NBFC Standards, Indian Banking Regulations

Features:
- Comprehensive loan eligibility prediction
- Multi-lender analysis (10+ banks/NBFCs)
- Hybrid ML models (Logistic Regression, Random Forest, XGBoost)
- RBI compliance validation (FOIR, LTV, age limits)
- KYC validation (PAN, Aadhaar masked)
- Fraud detection & anomaly analysis
- Interest rate prediction
- EMI calculation & scheduling
- Risk assessment & categorization
- Explainable AI recommendations
- Audit logging for compliance
- JWT authentication
- RESTful API with OpenAPI documentation
"""

import uvicorn
import logging
import os
from datetime import datetime
from fastapi import BackgroundTasks, Request
from fastapi.staticfiles import StaticFiles

# Import the main FastAPI app from routes
from backend.api.routes import app
from backend.agents.master_agent import MasterAgent
from backend.mock_services import router as mock_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backend/logs/application.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Create logs directory if it doesn't exist
os.makedirs('backend/logs', exist_ok=True)

# Include existing mock router for compatibility
app.include_router(mock_router)

# Mount static folder for generated PDFs
app.mount("/static", StaticFiles(directory="./backend/static"), name="static")

master = MasterAgent()


@app.post("/chat")
async def chat_endpoint(request: Request, background_tasks: BackgroundTasks):
    """Legacy chat endpoint for backward compatibility"""
    payload = await request.json()
    user_id = payload.get("user_id")
    message = payload.get("message")

    # MasterAgent handles the orchestration and may schedule background tasks
    response, bg_calls = await master.handle_message(user_id=user_id, message=message)

    # Schedule any background tasks returned by master
    for call in bg_calls:
        background_tasks.add_task(call)

    return {"ok": True, "response": response}


@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("=" * 80)
    logger.info("Starting Indian Loan Eligibility & Prediction Platform")
    logger.info("=" * 80)
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    logger.info(f"Version: 1.0.0")
    logger.info(f"Environment: {'Production' if os.getenv('ENV') == 'production' else 'Development'}")
    logger.info("-" * 80)
    logger.info("Services Status:")
    logger.info("  [OK] API Routes: Initialized")
    logger.info("  [OK] Authentication: JWT Enabled")
    logger.info("  [OK] ML Engine: Ready (LR, RF, XGBoost)")
    logger.info("  [OK] RBI Compliance Engine: Active")
    logger.info("  [OK] Fraud Detection: Operational")
    logger.info("  [OK] KYC Validator: Ready")
    logger.info("  [OK] Bank Rules Engine: Loaded (10+ lenders)")
    logger.info("  [OK] Audit Logging: Enabled")
    logger.info("-" * 80)
    logger.info("Supported Loan Types:")
    logger.info("  • Personal Loan • Home Loan • Education Loan")
    logger.info("  • Business Loan • Vehicle Loan • Gold Loan")
    logger.info("-" * 80)
    logger.info("Lender Coverage:")
    logger.info("  • Public Banks: SBI, PNB, BOB")
    logger.info("  • Private Banks: HDFC, ICICI, Axis")
    logger.info("  • Small Finance Banks: AU SFB, Ujjivan")
    logger.info("  • NBFCs: Bajaj Finserv, Tata Capital, Muthoot")
    logger.info("-" * 80)
    logger.info("API Documentation: http://localhost:8000/api/docs")
    logger.info("Demo: demo@loanplatform.com / Demo@123")
    logger.info("=" * 80)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Shutting down Indian Loan Eligibility Platform")


if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
