                                                                                                                                                                                                                       # Indian Loan Eligibility & Prediction Platform

**Production-Grade Fintech Solution for Indian Banking and NBFC Lending**

## 🏆 Overview

A comprehensive, production-ready loan eligibility, interest rate, and sanction amount prediction platform designed specifically for the Indian financial sector. Built with 10+ years of domain expertise in Indian banking, RBI compliance, NBFC lending, and credit-risk modeling.                                            
                                                                                                                                                                                                                                   
### Key Features

✅ **Comprehensive Eligibility Assessment**
- Multi-lender analysis (10+ banks/NBFCs)
- Public Banks, Private Banks, Small Finance Banks, NBFCs
- All loan types: Personal, Home, Education, Business, Vehicle, Gold, LAP

✅ **Hybrid ML Models**
- Logistic Regression (interpretable baseline)
- Random Forest (ensemble learning)
- XGBoost (gradient boosting)
- 50-50 rule-based + ML hybrid scoring

✅ **RBI Compliance**
- FOIR (Fixed Obligation to Income Ratio) validation
- LTV (Loan to Value) calculations
- Age-based lending limits
- Income multiplier logic
- Dynamic bank rules without hard-coded approvals

✅ **Security & Fraud Detection**
- KYC validation (PAN, Aadhaar masked)
- Multi-layer fraud detection
- Anomaly detection algorithms
- Identity verification
- Income fraud detection
- Credit fraud patterns

✅ **Explainable AI**
- Reason codes for decisions
- Approval/rejection factors
- Feature importance analysis
- Credit score improvement tips
- Eligibility enhancement suggestions

✅ **Production-Ready**
- JWT/OAuth authentication
- RESTful APIs with OpenAPI docs
- Audit logging for compliance
- Structured JSON responses
- Error handling & validation
- Scalable architecture

---

## 🏗️ Architecture

```
backend/
├── api/
│   ├── routes.py              # REST API endpoints
│   └── __init__.py
├── models/
│   ├── schemas.py             # Pydantic data models
│   └── __init__.py
├── services/
│   ├── eligibility_engine.py  # Master prediction engine
│   ├── ml_engine.py           # ML models (LR, RF, XGBoost)
│   ├── rbi_compliance.py      # RBI rules & bank database
│   ├── fraud_detection.py     # Fraud & anomaly detection
│   ├── kyc_validator.py       # KYC validation service
│   ├── auth_service.py        # JWT authentication
│   ├── audit_logger.py        # Compliance audit logging
│   └── __init__.py
├── main.py                    # Application entry point
└── requirements.txt           # Python dependencies
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
cd project-silk-ai

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Run the Application

```bash
# Start the server
python -m backend.main

# Or use uvicorn directly
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Access API Documentation

- **Swagger UI:** http://localhost:8000/api/docs
- **ReDoc:** http://localhost:8000/api/redoc
- **Health Check:** http://localhost:8000/api/health

---

## 🔐 Authentication

### Demo Credentials

```
Username: demo@loanplatform.com
Password: Demo@123
```

### Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo@loanplatform.com",
    "password": "Demo@123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### Using Token

Include the access token in all API requests:

```bash
Authorization: Bearer <access_token>
```

---

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh access token

### Loan Eligibility
- `POST /api/loan/predict-eligibility` - Comprehensive eligibility prediction
- `POST /api/loan/quick-check` - Quick pre-qualification check

### Lender Information
- `GET /api/lenders` - Get all lenders
- `GET /api/lenders/by-type/{lender_type}` - Get lenders by type
- `GET /api/lenders/for-loan-type/{loan_type}` - Get lenders for loan type

### Utilities
- `POST /api/utils/calculate-emi` - Calculate EMI
- `POST /api/utils/calculate-foir` - Calculate FOIR
- `GET /api/loan-types` - Get supported loan types
- `GET /api/lender-types` - Get lender types

### System
- `GET /api/health` - Health check
- `GET /api/status` - System status

---

## 💼 Supported Lenders

### Public Sector Banks
- State Bank of India (SBI)
- Punjab National Bank (PNB)
- Bank of Baroda (BOB)

### Private Sector Banks
- HDFC Bank
- ICICI Bank
- Axis Bank

### Small Finance Banks
- AU Small Finance Bank
- Ujjivan Small Finance Bank

### NBFCs
- Bajaj Finserv
- Tata Capital
- Muthoot Finance

---

## 📋 Loan Types Supported

1. **Personal Loan** - Unsecured personal financing
2. **Home Loan** - Residential property purchase
3. **Education Loan** - Higher education financing
4. **Business Loan** - SME and business financing
5. **Vehicle Loan** - Two-wheeler and four-wheeler
6. **Gold Loan** - Loan against gold ornaments
7. **Loan Against Property (LAP)** - Secured loan against property

---

## 🔍 Sample Request/Response

### Predict Eligibility

**Request:**
```json
POST /api/loan/predict-eligibility
Authorization: Bearer <token>
Content-Type: application/json

{
  "loan_type": "Personal Loan",
  "loan_amount_requested": 500000,
  "loan_tenure_months": 36,
  "loan_purpose": "Home renovation and debt consolidation",
  "personal_info": {
    "full_name": "Rajesh Kumar",
    "date_of_birth": "1990-05-15",
    "age": 34,
    "gender": "Male",
    "marital_status": "Married",
    "number_of_dependents": 2,
    "father_name": "Ram Kumar",
    "mother_name": "Sita Devi",
    "email": "rajesh.kumar@example.com",
    "mobile_number": "9876543210",
    "current_address": "123 MG Road, Bangalore",
    "permanent_address": "123 MG Road, Bangalore",
    "city": "Bangalore",
    "state": "Karnataka",
    "pincode": "560001",
    "residence_type": "Owned",
    "years_at_current_address": 5.0
  },
  "kyc_info": {
    "pan_number": "ABCDE1234F",
    "aadhaar_number_masked": "XXXX-XXXX-5678",
    "pan_verified": true,
    "aadhaar_verified": true,
    "kyc_status": "Verified"
  },
  "employment_info": {
    "employment_type": "Salaried",
    "employer_name": "Tech Corp India Pvt Ltd",
    "job_title": "Software Engineer",
    "years_with_current_employer": 3.5,
    "total_work_experience": 8.0,
    "monthly_gross_income": 100000,
    "monthly_net_income": 85000,
    "annual_income": 1200000
  },
  "credit_info": {
    "cibil_score": 750,
    "credit_history_length_months": 60,
    "total_accounts": 5,
    "active_accounts": 3,
    "total_existing_loans": 1,
    "total_outstanding_amount": 200000,
    "total_emi_obligations": 15000,
    "dpd_last_12_months": 0,
    "number_of_enquiries_last_3_months": 1,
    "credit_card_utilization_ratio": 35.0
  },
  "financial_profile": {
    "total_savings": 150000,
    "fixed_deposits": 200000,
    "property_value": 5000000
  },
  "banking_info": {
    "primary_bank_name": "HDFC Bank",
    "account_number_masked": "XXXX-5432",
    "ifsc_code": "HDFC0001234",
    "account_type": "Savings",
    "account_vintage_months": 48,
    "average_monthly_balance": 75000,
    "number_of_bounced_transactions": 0
  },
  "document_info": {
    "pan_card_uploaded": true,
    "aadhaar_card_uploaded": true,
    "salary_slips_uploaded": true,
    "bank_statements_uploaded": true
  }
}
```

**Response:**
```json
{
  "application_id": "LOAN20241228143022",
  "timestamp": "2024-12-28T14:30:22.123456",
  "overall_eligible": true,
  "total_eligible_lenders": 8,
  "applicant_risk_category": "Low Risk",
  "applicant_creditworthiness_score": 78.5,
  "best_lender": {
    "lender_name": "State Bank of India",
    "lender_type": "Public Sector Bank",
    "is_eligible": true,
    "approval_probability": 85.5,
    "recommended_sanction_amount": 500000,
    "estimated_interest_rate": 10.5,
    "emi_amount": 16216.37,
    "optimal_tenure_months": 36,
    "risk_category": "Low Risk",
    "foir_ratio": 0.367,
    "approval_factors": [
      "✓ Excellent credit score (750) - Strong positive factor",
      "✓ Good monthly income (₹85,000) - Positive",
      "✓ No payment delays - Excellent repayment history",
      "✓ Low debt burden (36.7%) - Strong positive"
    ]
  },
  "top_3_lenders": [...],
  "average_interest_rate": 11.2,
  "median_sanction_amount": 475000,
  "best_interest_rate": 10.5,
  "highest_sanction_amount": 500000,
  "credit_score_improvement_tips": [
    "Pay all EMIs and credit card bills on time for next 6 months",
    "Reduce credit card utilization below 30%"
  ],
  "compliance_disclaimer": "This is an indicative assessment. Final loan approval is subject to bank's credit policy and documentation.",
  "rbi_disclaimer": "Interest rates and terms are subject to RBI guidelines and individual lender policies."
}
```

---

## 🧪 Testing

### Quick Eligibility Check

```bash
curl -X POST http://localhost:8000/api/loan/quick-check \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "loan_type": "Personal Loan",
    "loan_amount": 300000,
    "monthly_income": 50000,
    "cibil_score": 720,
    "existing_emi": 5000
  }'
```

### Calculate EMI

```bash
curl -X POST http://localhost:8000/api/utils/calculate-emi \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "principal": 500000,
    "interest_rate": 10.5,
    "tenure_months": 36
  }'
```

---

## 🔒 Security Features

### Authentication
- JWT tokens with 1-hour expiry
- Refresh tokens for seamless renewal
- Secure password hashing with bcrypt

### Fraud Detection
- Multi-layer fraud scoring
- Identity verification
- Income fraud detection
- Credit fraud patterns
- Banking behavior analysis
- Document verification checks

### Data Protection
- PII masking in audit logs
- Secure KYC handling
- Aadhaar masked storage (last 4 digits only)
- PAN validation without storage

### Audit Logging
- Complete audit trail
- Compliance tracking
- API access logging
- Authentication events
- Error tracking

---

## 📈 ML Models

### 1. Logistic Regression
- Interpretable baseline model
- Rule-based feature engineering
- Credit score, income, employment stability
- 40% weight in hybrid model

### 2. Random Forest
- Ensemble decision trees
- Handles non-linear relationships
- Robust to outliers
- 30% weight in hybrid model

### 3. XGBoost (Gradient Boosting)
- Advanced gradient boosting
- High predictive accuracy
- Feature importance analysis
- 30% weight in hybrid model

### Feature Engineering
- 40+ engineered features
- Credit behavior signals
- Income stability indicators
- Debt ratios (FOIR, DTI, LTV)
- Banking patterns
- Employment metrics

---

## 🏛️ RBI Compliance

### FOIR Validation
- Maximum 55% FOIR (RBI guideline)
- Lender-specific FOIR limits
- Real-time calculation
- Available EMI capacity

### LTV Ratios
- Home Loan: 75-90% (amount-based)
- Vehicle Loan: 80-90%
- Gold Loan: 75%
- LAP: 65%

### Age Limits
- Minimum age: 18 years
- Maximum age at maturity: 70 years
- Tenure-based validation

### Income Multipliers
- Personal Loan: 10-30x monthly income
- Home Loan: 36-72x monthly income
- Vehicle Loan: 12-24x monthly income
- Business Loan: 20-40x monthly income

---

## 🎯 Use Cases

### For Borrowers
- Pre-qualification before applying
- Compare multiple lenders
- Understand approval chances
- Get interest rate estimates
- Receive credit improvement tips

### For Lenders
- Automated eligibility screening
- Risk-based pricing
- Fraud detection
- Compliance validation
- Credit assessment

### For Fintech Platforms
- White-label loan comparison
- Lead generation
- Embedded finance
- Credit decisioning API
- Marketplace integration

---

## 🔧 Configuration

### Environment Variables

Create `.env` file:

```bash
# Application
ENV=development
DEBUG=true

# Security
JWT_SECRET_KEY=your-secret-key-change-in-production-2024
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Database (optional - for production)
DATABASE_URL=postgresql://user:password@localhost:5432/loandb

# External APIs (optional)
CIBIL_API_KEY=your_cibil_api_key
NSDL_API_KEY=your_nsdl_pan_api_key
UIDAI_API_KEY=your_uidai_api_key
```

---

## 📦 Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENV=production
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
    volumes:
      - ./backend/logs:/app/backend/logs
```

### Cloud Deployment

**AWS:**
- ECS/Fargate for containerized deployment
- RDS for PostgreSQL database
- S3 for document storage
- CloudWatch for logging

**Azure:**
- Azure Container Instances
- Azure Database for PostgreSQL
- Azure Blob Storage
- Azure Monitor

**GCP:**
- Cloud Run
- Cloud SQL
- Cloud Storage
- Cloud Logging

---

## 📚 Documentation

### Code Documentation
- Comprehensive docstrings
- Type hints throughout
- Inline comments for complex logic
- OpenAPI/Swagger specifications

### API Documentation
- Interactive Swagger UI
- ReDoc documentation
- Example requests/responses
- Authentication guide

---

## 🤝 Contributing

This is a production-grade reference implementation. For modifications:

1. Maintain RBI compliance
2. Follow security best practices
3. Update audit logging
4. Test fraud detection
5. Validate ML models

---

## 📄 License

This is a proprietary fintech solution. All rights reserved.

---

## ⚠️ Disclaimer

This platform provides **indicative loan eligibility assessments** based on data provided. Final loan approval is subject to:

- Individual lender's credit policies
- Complete documentation verification
- Physical verification requirements
- Management discretion
- RBI guidelines and regulations

Interest rates, loan amounts, and terms are subject to change based on lender policies and market conditions.

---

## 🆘 Support

For technical support or queries:
- **Email:** support@loanplatform.com
- **Documentation:** http://localhost:8000/api/docs
- **API Status:** http://localhost:8000/api/health

---

## 🎓 Credits

**Designed by:** Senior Full-Stack Engineer & Fintech System Architect  
**Domain Expertise:** 10+ years in Indian Banking, RBI Compliance, NBFC Lending, Credit-Risk Modeling  
**Version:** 1.0.0  
**Last Updated:** December 28, 2024

---

**Built with ❤️ for the Indian Fintech Ecosystem**
