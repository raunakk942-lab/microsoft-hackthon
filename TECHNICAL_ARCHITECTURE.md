# 🏗️ Technical Architecture - Indian Loan Eligibility Platform

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                             │
│  ┌────────────┐  ┌────────────┐  ┌─────────────┐               │
│  │   Web UI   │  │  Mobile    │  │  API Client │               │
│  │  (React)   │  │    App     │  │   (cURL)    │               │
│  └────────────┘  └────────────┘  └─────────────┘               │
└─────────────────────────────────────────────────────────────────┘
                            ▼ HTTP/HTTPS
┌─────────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                           │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  FastAPI Application (backend/api/routes.py)             │  │
│  │  • REST Endpoints                                         │  │
│  │  • JWT Authentication                                     │  │
│  │  • Request Validation (Pydantic)                         │  │
│  │  • CORS Middleware                                        │  │
│  │  • Error Handling                                         │  │
│  │  • OpenAPI Documentation                                  │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Service Layer                                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Eligibility Engine (eligibility_engine.py)             │   │
│  │  Master orchestrator for loan prediction                │   │
│  └──────────────────────────────────────────────────────────┘   │
│           ▼           ▼           ▼           ▼                 │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌──────────┐ │
│  │ KYC         │ │ Fraud       │ │ RBI         │ │ ML       │ │
│  │ Validator   │ │ Detector    │ │ Compliance  │ │ Engine   │ │
│  └─────────────┘ └─────────────┘ └─────────────┘ └──────────┘ │
│  ┌─────────────┐ ┌─────────────┐                               │
│  │ Auth        │ │ Audit       │                               │
│  │ Service     │ │ Logger      │                               │
│  └─────────────┘ └─────────────┘                               │
└─────────────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data Layer                                  │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐              │
│  │  Lender DB  │ │  User DB    │ │  Audit Log  │              │
│  │  (In-Memory)│ │  (Future)   │ │  (File)     │              │
│  └─────────────┘ └─────────────┘ └─────────────┘              │
└─────────────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                External Integration Layer (Future)               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │ CIBIL    │ │ NSDL     │ │ UIDAI    │ │ GST      │          │
│  │ API      │ │ PAN API  │ │ eKYC     │ │ Portal   │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Architecture

### 1. API Gateway Layer

**File:** `backend/api/routes.py`

**Responsibilities:**
- RESTful endpoint exposure
- Request/response validation
- Authentication & authorization
- Rate limiting (future)
- API documentation (OpenAPI/Swagger)

**Key Features:**
- FastAPI framework
- Pydantic models for validation
- JWT token-based auth
- CORS support
- Automatic OpenAPI docs

**Endpoints:**
```
Authentication:
  POST /api/auth/login
  POST /api/auth/refresh

Loan Eligibility:
  POST /api/loan/predict-eligibility
  POST /api/loan/quick-check

Lenders:
  GET /api/lenders
  GET /api/lenders/by-type/{type}
  GET /api/lenders/for-loan-type/{type}

Utilities:
  POST /api/utils/calculate-emi
  POST /api/utils/calculate-foir
  GET /api/loan-types
  GET /api/lender-types

System:
  GET /api/health
  GET /api/status
  GET /
```

---

### 2. Eligibility Engine

**File:** `backend/services/eligibility_engine.py`

**Class:** `LoanEligibilityEngine`

**Core Algorithm:**

```python
def predict_comprehensive_eligibility(application):
    # 1. KYC Verification
    kyc_valid = kyc_validator.verify(application)
    if not kyc_valid:
        return rejection_response
    
    # 2. Fraud Detection
    fraud_result = fraud_detector.detect(application)
    if fraud_result.auto_reject:
        return fraud_rejection_response
    
    # 3. Normalize Credit Score
    cibil = normalize_bureau_score(application.credit_info)
    
    # 4. Calculate Applicant Creditworthiness
    creditworthiness = calculate_creditworthiness(application, cibil)
    
    # 5. Get Candidate Lenders
    lenders = get_lenders_for_loan_type(application.loan_type)
    
    # 6. Evaluate Each Lender
    results = []
    for lender in lenders:
        result = evaluate_lender(application, lender, cibil)
        results.append(result)
    
    # 7. Sort by Approval Probability
    results.sort(key=lambda x: x.approval_probability, reverse=True)
    
    # 8. Generate Comprehensive Prediction
    return generate_prediction(results, application)
```

**Lender Evaluation Flow:**

```
For each lender:
  1. Check basic eligibility (age, income, credit score)
  2. Calculate interest rate (credit-score based)
  3. Calculate EMI
  4. Calculate FOIR (Fixed Obligation to Income Ratio)
  5. Validate FOIR compliance
  6. Calculate DTI (Debt to Income)
  7. Calculate maximum eligible amount
  8. Get rule-based score (credit, FOIR, DTI, employment)
  9. Get ML model score (ensemble prediction)
  10. Calculate hybrid score (50% rule + 50% ML)
  11. Determine eligibility
  12. Calculate recommended sanction
  13. Assess risk category
  14. Generate EMI schedule
  15. Determine optimal tenure
  16. Generate approval/rejection factors
  17. Create explainable AI recommendations
  18. Return LoanEligibilityResult
```

---

### 3. ML Engine

**File:** `backend/services/ml_engine.py`

**Class:** `MLCreditScoreEngine`

**Model Architecture:**

```
Input Features (40+)
    ▼
┌─────────────────────────────────────────┐
│         Feature Engineering             │
│  • Personal: age, dependents, address   │
│  • Employment: income, tenure, type     │
│  • Credit: score, history, DPD          │
│  • Financial: assets, liabilities, net  │
│  • Banking: balance, bounces, vintage   │
│  • Derived: ratios, stability scores    │
└─────────────────────────────────────────┘
    ▼           ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│ Logistic │ │ Random   │ │ XGBoost  │
│Regression│ │ Forest   │ │          │
│(40% wt.) │ │(30% wt.) │ │(30% wt.) │
└──────────┘ └──────────┘ └──────────┘
    │           │           │
    └───────────┴───────────┘
              ▼
    ┌──────────────────┐
    │ Ensemble Score   │
    │ (Weighted Avg)   │
    └──────────────────┘
              ▼
    ┌──────────────────┐
    │ Hybrid Score     │
    │ 50% Rule-based   │
    │ 50% ML Score     │
    └──────────────────┘
              ▼
       Approval Probability
```

**Feature Importance:**
```
1. CIBIL Score           (25%)
2. Monthly Income        (15%)
3. DPD Last 12 Months    (12%)
4. EMI/Income Ratio      (10%)
5. Written-off Accounts  (8%)
6. Employment Tenure     (7%)
7. Banking Bounces       (6%)
8. Total EMI             (5%)
9. Credit Utilization    (5%)
10. Age                  (4%)
11. Net Worth            (3%)
```

**Model Training Approach (Future):**

```python
# Data collection
X_train, y_train = load_historical_data()

# Feature engineering
features = feature_engineer(X_train)

# Model training
lr_model = LogisticRegression().fit(X_train, y_train)
rf_model = RandomForestClassifier().fit(X_train, y_train)
xgb_model = XGBClassifier().fit(X_train, y_train)

# Ensemble
predictions = (0.4 * lr_model.predict_proba(X_test) +
               0.3 * rf_model.predict_proba(X_test) +
               0.3 * xgb_model.predict_proba(X_test))
```

---

### 4. RBI Compliance Engine

**File:** `backend/services/rbi_compliance.py`

**Classes:** 
- `RBIComplianceEngine`
- `DynamicBankRulesEngine`

**Key Validations:**

```python
# FOIR Validation
max_foir = 0.55  # RBI guideline
actual_foir = (existing_emi + proposed_emi) / monthly_income
compliant = actual_foir <= max_foir

# Age Validation
min_age = 18
max_age_at_maturity = 70
age_at_maturity = current_age + (tenure_months / 12)
compliant = min_age <= current_age and age_at_maturity <= max_age_at_maturity

# LTV Validation (Secured Loans)
ltv_ratios = {
    "Home Loan": {
        "up_to_30L": 0.90,
        "30L_to_75L": 0.80,
        "above_75L": 0.75
    },
    "Vehicle Loan": 0.80,
    "Gold Loan": 0.75,
    "LAP": 0.65
}
actual_ltv = loan_amount / asset_value
compliant = actual_ltv <= max_ltv

# Maximum Eligible Loan
available_emi = (monthly_income * max_foir) - existing_emi
# Using EMI formula to calculate loan amount
max_loan = available_emi * ((1+r)^n - 1) / (r * (1+r)^n)
# Also cap by income multiplier
max_by_income = monthly_income * income_multiplier[loan_type]
max_eligible = min(max_loan, max_by_income)
```

**Lender Database Structure:**

```python
lender = {
    "lender_id": "SBI001",
    "lender_name": "State Bank of India",
    "lender_type": "Public Sector Bank",
    "active": True,
    
    # Eligibility Criteria
    "min_age": 21,
    "max_age": 65,
    "min_income_salaried": 15000,
    "min_income_self_employed": 25000,
    "min_cibil_score": 650,
    
    # Loan Parameters
    "min_loan_amount": 50000,
    "max_loan_amount": 50000000,
    "min_tenure_months": 6,
    "max_tenure_months": 360,
    
    # Interest Rates
    "base_interest_rate": 9.5,
    "min_interest_rate": 8.40,
    "max_interest_rate": 15.0,
    "interest_rate_by_cibil": {
        "750-900": 9.5,
        "700-749": 10.5,
        "650-699": 12.5
    },
    
    # Risk Parameters
    "max_foir": 0.50,
    "max_ltv": 0.90,
    
    # Fees
    "processing_fee_percentage": 1.5,
    "processing_fee_min": 1000,
    "processing_fee_max": 50000,
    
    # Supported Products
    "supported_loan_types": [
        "Personal Loan",
        "Home Loan",
        "Education Loan",
        "Vehicle Loan",
        "Business Loan"
    ]
}
```

---

### 5. Fraud Detection Engine

**File:** `backend/services/fraud_detection.py`

**Class:** `FraudDetectionEngine`

**Detection Layers:**

```
┌────────────────────────────────────────────┐
│     Layer 1: Identity Fraud Checks         │
│  • Age anomalies                           │
│  • PAN/Aadhaar verification                │
│  • Mobile number patterns                  │
│  • Disposable email detection              │
│  • Address consistency                     │
└────────────────────────────────────────────┘
              ▼
┌────────────────────────────────────────────┐
│     Layer 2: Income Fraud Checks           │
│  • Income vs banking mismatch              │
│  • Salary credit history                   │
│  • Income consistency                      │
│  • Employment tenure                       │
│  • Cash deposit patterns                   │
└────────────────────────────────────────────┘
              ▼
┌────────────────────────────────────────────┐
│     Layer 3: Credit Fraud Checks           │
│  • Multiple enquiries (credit shopping)    │
│  • Thin file (synthetic identity)          │
│  • Recent defaults/write-offs              │
│  • Delinquency patterns                    │
│  • High credit utilization (bust-out)      │
└────────────────────────────────────────────┘
              ▼
┌────────────────────────────────────────────┐
│     Layer 4: Banking Anomalies             │
│  • Account vintage                         │
│  • Bounced transactions                    │
│  • Balance patterns                        │
│  • Transaction volume mismatch             │
└────────────────────────────────────────────┘
              ▼
┌────────────────────────────────────────────┐
│     Layer 5: Application Patterns          │
│  • Loan amount vs income ratio             │
│  • Co-applicant inconsistencies            │
│  • Tenure appropriateness                  │
└────────────────────────────────────────────┘
              ▼
┌────────────────────────────────────────────┐
│     Layer 6: Document Verification         │
│  • Mandatory document checks               │
│  • Document quality scores                 │
└────────────────────────────────────────────┘
              ▼
┌────────────────────────────────────────────┐
│     Layer 7: Cross-Reference Validation    │
│  • PAN-Banking consistency                 │
│  • Income-Asset consistency                │
│  • Address consistency                     │
└────────────────────────────────────────────┘
              ▼
       Fraud Risk Score (0-100)
              ▼
       Risk Level Classification
       • Low (0-20)
       • Medium (21-40)
       • High (41-70)
       • Critical (71-100)
```

**Fraud Scoring Formula:**

```python
fraud_score = weighted_sum([
    identity_fraud_score * 0.20,
    income_fraud_score * 0.20,
    credit_fraud_score * 0.15,
    banking_anomaly_score * 0.15,
    application_pattern_score * 0.15,
    document_score * 0.10,
    cross_reference_score * 0.05
])

if fraud_score >= 70:
    action = "AUTO_REJECT"
elif fraud_score >= 40:
    action = "MANUAL_REVIEW"
else:
    action = "PROCEED"
```

---

### 6. KYC Validator

**File:** `backend/services/kyc_validator.py`

**Class:** `KYCValidator`

**Validation Flow:**

```
1. PAN Validation
   Format: AAAAA9999A
   ├─ Structure check
   ├─ Checksum validation
   ├─ Person type validation
   ├─ Surname initial match
   └─ NSDL API verification (future)

2. Aadhaar Validation (Masked)
   Format: XXXX-XXXX-1234
   ├─ Format check
   ├─ Pattern validation
   └─ UIDAI OTP verification (future)

3. GSTIN Validation (Self-Employed)
   Format: 22AAAAA0000A1Z5
   ├─ Structure validation
   ├─ State code match
   ├─ PAN extraction & match
   └─ GST Portal verification (future)

4. IFSC Validation
   Format: ABCD0123456
   ├─ Structure check
   ├─ Bank code extraction
   └─ RBI IFSC database check

5. Comprehensive KYC Check
   ├─ All document validations
   ├─ Cross-reference checks
   ├─ Name consistency
   ├─ Age verification
   └─ Address completeness
```

---

### 7. Authentication Service

**File:** `backend/services/auth_service.py`

**Class:** `AuthService`

**JWT Token Structure:**

```json
{
  "sub": "user@example.com",
  "user_id": "user_001",
  "role": "user",
  "exp": 1703780422,
  "type": "access"
}
```

**Security Features:**
- bcrypt password hashing
- JWT tokens with HS256 algorithm
- Token expiration (1 hour access, 7 days refresh)
- Token type validation
- Secure secret key management

---

### 8. Audit Logger

**File:** `backend/services/audit_logger.py`

**Class:** `AuditLogger`

**Logged Events:**
```
1. Application Submission
   - Application ID
   - User ID
   - Request data (PII masked)
   - Timestamp
   - IP address

2. Eligibility Check
   - Application ID
   - Response data
   - Status
   - Timestamp

3. KYC Verification
   - Verification status
   - Verification details
   - Timestamp

4. Fraud Detection
   - Fraud score
   - Risk level
   - Flags raised
   - Timestamp

5. Authentication Events
   - Login/logout
   - Token refresh
   - Failed attempts

6. API Access
   - Endpoint accessed
   - Method
   - Status code
   - User ID
   - IP address

7. Errors
   - Module
   - Error message
   - Stack trace
   - Timestamp
```

**PII Masking:**
```python
# Mobile: 9876543210 → XXXXXX3210
# Email: user@domain.com → u****@domain.com
# PAN: ABCDE1234F → ***MASKED***
# Aadhaar: XXXX-XXXX-5678 → ***MASKED***
```

---

## Data Models

### Core Schemas

**File:** `backend/models/schemas.py`

**Key Models:**

```python
1. PersonalInformation
   - Demographics (name, DOB, age, gender)
   - Contact (email, mobile)
   - Address (current, permanent, pincode)
   - Residence details

2. KYCInformation
   - PAN number
   - Aadhaar (masked)
   - Other IDs (passport, DL, voter ID)
   - Verification status

3. EmploymentInformation
   - Employment type (salaried/self-employed)
   - Employer details
   - Income (gross, net, annual)
   - Other income sources
   - Stability metrics

4. CreditInformation
   - Bureau scores (CIBIL, Experian, Equifax, CRIF)
   - Credit history
   - Account details
   - Delinquency (DPD)
   - Enquiries
   - Defaults/Write-offs

5. FinancialProfile
   - Assets (savings, FD, MF, property, etc.)
   - Liabilities (outstanding loans)
   - Net worth

6. BankingInformation
   - Bank details (name, account, IFSC)
   - Account vintage
   - Balance patterns
   - Transaction analysis
   - Bounces/cheque returns

7. DocumentInformation
   - Document types
   - Upload status
   - Verification status

8. LoanApplicationRequest
   - Loan details (type, amount, tenure)
   - All above information
   - Co-applicant (optional)

9. LenderProfile
   - Lender details
   - Eligibility criteria
   - Interest rates
   - FOIR/LTV limits
   - Fees structure

10. LoanEligibilityResult
    - Lender-specific result
    - Eligibility status
    - Approval probability
    - Sanction amounts
    - Interest rates
    - EMI details
    - Risk assessment
    - Explainable factors

11. ComprehensiveLoanPrediction
    - Overall prediction
    - All lender results
    - Best recommendations
    - Insights & tips
    - Future forecasting
```

---

## Deployment Architecture

### Development
```
Local Machine
  ├─ Python 3.9+ virtual environment
  ├─ FastAPI app with reload
  ├─ File-based logging
  └─ In-memory lender database
```

### Production (Recommended)

```
┌─────────────────────────────────────────┐
│         Load Balancer / API Gateway      │
│         (AWS ALB / Azure App Gateway)    │
└─────────────────────────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│     Container Orchestration              │
│     (Kubernetes / ECS / App Service)     │
│  ┌────────┐  ┌────────┐  ┌────────┐    │
│  │ API    │  │ API    │  │ API    │    │
│  │ Pod 1  │  │ Pod 2  │  │ Pod 3  │    │
│  └────────┘  └────────┘  └────────┘    │
└─────────────────────────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│         Database Layer                   │
│  ┌────────────┐  ┌────────────┐        │
│  │ PostgreSQL │  │   Redis    │        │
│  │  (Primary) │  │  (Cache)   │        │
│  └────────────┘  └────────────┘        │
└─────────────────────────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│      External Services                   │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐  │
│  │CIBIL │ │ NSDL │ │UIDAI │ │ GST  │  │
│  └──────┘ └──────┘ └──────┘ └──────┘  │
└─────────────────────────────────────────┘
```

---

## Performance Considerations

### Response Times (Target)
- Quick Check: <500ms
- Full Prediction: <2s
- Lender List: <200ms
- EMI Calculation: <100ms

### Scalability
- Horizontal scaling via containers
- Stateless API design
- Database connection pooling
- Caching layer (Redis)

### Security
- HTTPS/TLS encryption
- JWT token authentication
- Rate limiting
- Input validation
- SQL injection prevention
- XSS protection

---

## Future Enhancements

1. **Database Integration**
   - PostgreSQL for persistent storage
   - Redis for caching
   - MongoDB for audit logs

2. **External API Integration**
   - CIBIL/Experian real-time credit check
   - NSDL PAN verification
   - UIDAI Aadhaar OTP verification
   - GST Portal validation

3. **Advanced ML**
   - Deep learning models
   - Real-time model training
   - A/B testing framework
   - Model monitoring

4. **Additional Features**
   - PDF report generation
   - Email notifications
   - SMS OTP verification
   - Document OCR
   - Video KYC
   - Multilingual support

5. **DevOps**
   - CI/CD pipeline
   - Automated testing
   - Monitoring & alerting
   - Auto-scaling
   - Blue-green deployment

---

**Architecture Version:** 1.0.0  
**Last Updated:** December 28, 2024
