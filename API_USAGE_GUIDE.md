# Production-Grade Indian Loan Eligibility Platform - API Usage Guide

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- pip package manager
- Virtual environment (recommended)

### Installation Steps

```bash
# 1. Navigate to project directory
cd project-silk-ai

# 2. Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Install dependencies
pip install -r backend/requirements.txt

# 4. Start the server
python -m backend.main
```

Server will start at: **http://localhost:8000**

---

## 🔐 Step 1: Authentication

### Login to Get Access Token

**Endpoint:** `POST /api/auth/login`

**Request:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo@loanplatform.com",
    "password": "Demo@123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJkZW1vQGxvYW5wbGF0Zm9ybS5jb20iLCJ1c2VyX2lkIjoiZGVtb191c2VyXzAwMSIsInJvbGUiOiJ1c2VyIiwiZXhwIjoxNzAzNzgwNDIyLCJ0eXBlIjoiYWNjZXNzIn0.xyz",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Save the `access_token`** - you'll need it for all subsequent API calls.

---

## 📊 Step 2: Quick Eligibility Check

Before submitting a full application, check basic eligibility.

**Endpoint:** `POST /api/loan/quick-check`

**Request:**
```bash
curl -X POST http://localhost:8000/api/loan/quick-check \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "loan_type": "Personal Loan",
    "loan_amount": 500000,
    "monthly_income": 75000,
    "cibil_score": 750,
    "existing_emi": 10000
  }'
```

**Response:**
```json
{
  "is_eligible": true,
  "approval_probability": 85,
  "estimated_interest_rate": 10.5,
  "foir": 0.36,
  "estimated_emi": 16216.37,
  "message": "Eligible for loan application",
  "recommendation": "Proceed with full application"
}
```

---

## 💼 Step 3: Get Available Lenders

### Get All Lenders

```bash
curl -X GET http://localhost:8000/api/lenders \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get Lenders for Specific Loan Type

```bash
curl -X GET http://localhost:8000/api/lenders/for-loan-type/Personal%20Loan \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
[
  {
    "lender_id": "SBI001",
    "lender_name": "State Bank of India",
    "lender_type": "Public Sector Bank",
    "min_cibil_score": 650,
    "min_income_salaried": 15000,
    "base_interest_rate": 9.5,
    "max_foir": 0.50
  },
  ...
]
```

---

## 🎯 Step 4: Submit Full Loan Application

**Endpoint:** `POST /api/loan/predict-eligibility`

This is the main endpoint that provides comprehensive eligibility prediction.

### Minimal Example

```bash
curl -X POST http://localhost:8000/api/loan/predict-eligibility \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d @minimal_application.json
```

**minimal_application.json:**
```json
{
  "loan_type": "Personal Loan",
  "loan_amount_requested": 300000,
  "loan_tenure_months": 36,
  "loan_purpose": "Home renovation",
  "personal_info": {
    "full_name": "Amit Sharma",
    "date_of_birth": "1988-03-15",
    "age": 36,
    "gender": "Male",
    "marital_status": "Married",
    "number_of_dependents": 2,
    "father_name": "Rajesh Sharma",
    "mother_name": "Sunita Sharma",
    "email": "amit.sharma@email.com",
    "mobile_number": "9876543210",
    "current_address": "Flat 302, Green Apartments, Sector 45, Gurgaon",
    "permanent_address": "Flat 302, Green Apartments, Sector 45, Gurgaon",
    "city": "Gurgaon",
    "state": "Haryana",
    "pincode": "122003",
    "residence_type": "Owned",
    "years_at_current_address": 4.0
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
    "employer_name": "Tech Solutions Pvt Ltd",
    "job_title": "Senior Software Engineer",
    "years_with_current_employer": 3.0,
    "total_work_experience": 10.0,
    "monthly_gross_income": 90000,
    "monthly_net_income": 75000,
    "annual_income": 1080000,
    "rental_income": 0,
    "other_income": 0,
    "spouse_income": 0
  },
  "credit_info": {
    "cibil_score": 750,
    "credit_history_length_months": 72,
    "total_accounts": 6,
    "active_accounts": 4,
    "closed_accounts": 2,
    "total_existing_loans": 1,
    "total_credit_cards": 2,
    "total_outstanding_amount": 150000,
    "total_emi_obligations": 12000,
    "dpd_last_12_months": 0,
    "dpd_last_24_months": 0,
    "number_of_enquiries_last_3_months": 1,
    "number_of_enquiries_last_6_months": 2,
    "has_written_off_accounts": false,
    "has_settled_accounts": false,
    "has_suit_filed": false,
    "credit_card_utilization_ratio": 30.0
  },
  "financial_profile": {
    "total_savings": 200000,
    "fixed_deposits": 300000,
    "mutual_funds": 150000,
    "property_value": 6000000,
    "home_loan_outstanding": 150000
  },
  "banking_info": {
    "primary_bank_name": "HDFC Bank",
    "account_number_masked": "XXXX-4532",
    "ifsc_code": "HDFC0001234",
    "account_type": "Savings",
    "account_vintage_months": 60,
    "average_monthly_balance": 80000,
    "average_quarterly_balance": 75000,
    "minimum_balance_maintained": 50000,
    "number_of_salary_credits": 6,
    "number_of_bounced_transactions": 0,
    "number_of_emi_bounces": 0,
    "cheque_bounce_count": 0,
    "total_credits_last_6_months": 450000,
    "total_debits_last_6_months": 400000
  },
  "document_info": {
    "pan_card_uploaded": true,
    "aadhaar_card_uploaded": true,
    "salary_slips_uploaded": true,
    "bank_statements_uploaded": true,
    "itr_uploaded": false,
    "document_verification_status": "Complete"
  },
  "has_co_applicant": false
}
```

### Response Structure

```json
{
  "application_id": "LOAN20241228150530",
  "timestamp": "2024-12-28T15:05:30.123456",
  "overall_eligible": true,
  "total_eligible_lenders": 8,
  
  "applicant_risk_category": "Low Risk",
  "applicant_creditworthiness_score": 78.5,
  
  "best_lender": {
    "lender_id": "SBI001",
    "lender_name": "State Bank of India",
    "lender_type": "Public Sector Bank",
    "is_eligible": true,
    "approval_probability": 87.5,
    "confidence_score": 85.2,
    
    "max_eligible_amount": 450000,
    "recommended_sanction_amount": 300000,
    "sanctioned_amount_range": {
      "min": 270000,
      "max": 450000
    },
    
    "estimated_interest_rate": 9.5,
    "interest_rate_range": {
      "min": 8.4,
      "max": 15.0
    },
    
    "emi_amount": 9658.34,
    "optimal_tenure_months": 36,
    "tenure_options": [12, 24, 36, 48, 60],
    
    "risk_category": "Low Risk",
    "risk_score": 22.5,
    "foir_ratio": 0.289,
    "dti_ratio": 0.167,
    
    "processing_fee": 4500,
    "total_cost": 347700,
    
    "approval_factors": [
      "✓ Excellent credit score (750) - Strong positive factor",
      "✓ Good monthly income (₹75,000) - Positive",
      "✓ No payment delays - Excellent repayment history",
      "✓ Stable salaried employment (3.0 years) - Positive",
      "✓ Low debt burden (28.9%) - Strong positive"
    ],
    
    "rejection_factors": [],
    
    "reason_codes": [
      "CREDIT_EXCELLENT",
      "FOIR_LOW",
      "REPAYMENT_CLEAN",
      "EMPLOYMENT_SALARIED"
    ],
    
    "recommendations": [],
    
    "emi_schedule": [
      {
        "month": 1,
        "emi": 9658.34,
        "principal": 7283.34,
        "interest": 2375.00,
        "balance": 292716.66
      },
      ...
    ],
    
    "rule_based_score": 82.0,
    "ml_model_score": 88.5,
    "hybrid_score": 85.25
  },
  
  "top_3_lenders": [...],
  
  "lender_results": [
    // All evaluated lenders
  ],
  
  "average_interest_rate": 10.8,
  "median_sanction_amount": 300000,
  "best_interest_rate": 9.5,
  "highest_sanction_amount": 350000,
  
  "credit_score_improvement_tips": [
    "Pay all EMIs and credit card bills on time for next 6 months",
    "Reduce credit card utilization below 30%"
  ],
  
  "eligibility_improvement_suggestions": [],
  
  "document_requirements": [
    "PAN Card",
    "Aadhaar Card",
    "Last 6 months bank statements",
    "Address proof",
    "Last 3 months salary slips",
    "Employment letter/offer letter"
  ],
  
  "future_eligibility_6_months": {
    "projected_credit_score": 768,
    "projected_monthly_emi": 6000,
    "estimated_eligibility_improvement": "12%",
    "recommendation": "With consistent payments, eligibility could improve in 6 months"
  },
  
  "future_eligibility_12_months": {
    "projected_credit_score": 786,
    "projected_monthly_emi": 0,
    "estimated_eligibility_improvement": "20%",
    "recommendation": "With consistent payments, eligibility could improve in 12 months"
  },
  
  "compliance_disclaimer": "This is an indicative assessment. Final loan approval is subject to bank's credit policy and documentation.",
  "rbi_disclaimer": "Interest rates and terms are subject to RBI guidelines and individual lender policies.",
  
  "prediction_model_version": "v1.0.0",
  "prediction_timestamp": "2024-12-28T15:05:30.123456",
  "fraud_risk_flag": false,
  "anomaly_detected": false
}
```

---

## 🧮 Step 5: Utility Calculations

### Calculate EMI

```bash
curl -X POST http://localhost:8000/api/utils/calculate-emi \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "principal": 300000,
    "interest_rate": 10.5,
    "tenure_months": 36
  }'
```

**Response:**
```json
{
  "principal": 300000,
  "interest_rate": 10.5,
  "tenure_months": 36,
  "monthly_emi": 9729.82,
  "total_payment": 350273.52,
  "total_interest": 50273.52
}
```

### Calculate FOIR

```bash
curl -X POST http://localhost:8000/api/utils/calculate-foir \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "monthly_income": 75000,
    "existing_emi": 12000,
    "proposed_emi": 9730
  }'
```

**Response:**
```json
{
  "monthly_income": 75000,
  "existing_emi": 12000,
  "proposed_emi": 9730,
  "total_obligations": 21730,
  "foir": 0.2897,
  "foir_percentage": 28.97,
  "is_within_rbi_limit": true,
  "rbi_max_foir": 0.55,
  "available_emi_capacity": 29250
}
```

---

## 📋 Complete Test Scenarios

### Scenario 1: High-Quality Applicant (High Approval)

```json
{
  "loan_type": "Personal Loan",
  "loan_amount_requested": 500000,
  "loan_tenure_months": 36,
  "personal_info": {
    "age": 35,
    "monthly_income": 100000
  },
  "credit_info": {
    "cibil_score": 780,
    "total_emi_obligations": 10000,
    "dpd_last_12_months": 0
  },
  "banking_info": {
    "number_of_bounced_transactions": 0
  }
}
```

**Expected:** 8-10 eligible lenders, 80-90% approval probability

---

### Scenario 2: Average Applicant (Moderate Approval)

```json
{
  "loan_type": "Personal Loan",
  "loan_amount_requested": 300000,
  "loan_tenure_months": 48,
  "personal_info": {
    "age": 30,
    "monthly_income": 40000
  },
  "credit_info": {
    "cibil_score": 700,
    "total_emi_obligations": 8000,
    "dpd_last_12_months": 15
  }
}
```

**Expected:** 5-7 eligible lenders, 60-70% approval probability

---

### Scenario 3: Risky Applicant (Low Approval)

```json
{
  "loan_type": "Personal Loan",
  "loan_amount_requested": 400000,
  "loan_tenure_months": 24,
  "personal_info": {
    "age": 28,
    "monthly_income": 30000
  },
  "credit_info": {
    "cibil_score": 640,
    "total_emi_obligations": 15000,
    "dpd_last_12_months": 60
  },
  "banking_info": {
    "number_of_bounced_transactions": 2
  }
}
```

**Expected:** 2-3 eligible lenders, 30-40% approval probability

---

## 🎨 Interactive API Testing

### Using Swagger UI

1. Open browser: http://localhost:8000/api/docs
2. Click "Authorize" button
3. Login with demo credentials
4. Copy the `access_token`
5. Paste in Authorization dialog
6. Try endpoints interactively

### Using Postman

1. Create new request
2. Set Authorization: Bearer Token
3. Paste access token
4. Import sample JSON
5. Send request

---

## 📊 Understanding Response Fields

### Approval Probability Scale
- **85-100%:** Very High - Strong approval chances
- **70-84%:** High - Good approval chances
- **50-69%:** Moderate - Fair approval chances
- **30-49%:** Low - Challenging approval
- **0-29%:** Very Low - Likely rejection

### Risk Categories
- **Very Low Risk:** Premium customers, best rates
- **Low Risk:** Standard good customers
- **Medium Risk:** Acceptable with conditions
- **High Risk:** Requires additional security
- **Very High Risk:** Likely rejection

### FOIR Thresholds
- **0-30%:** Excellent capacity
- **31-40%:** Good capacity
- **41-50%:** Acceptable capacity
- **51-55%:** Tight capacity (RBI limit)
- **>55%:** Exceeds RBI limit

---

## 🔍 Troubleshooting

### Error: "Token has expired"
**Solution:** Login again to get a new token

### Error: "Invalid credentials"
**Solution:** Check username/password (case-sensitive)

### Error: "FOIR exceeds limit"
**Solution:** Reduce loan amount or tenure

### Error: "Credit score below minimum"
**Solution:** Improve credit score or try NBFC lenders

---

## 💡 Best Practices

1. **Always authenticate first** before making API calls
2. **Save the access token** for reuse (valid for 1 hour)
3. **Provide complete data** for accurate predictions
4. **Test with quick-check** before full application
5. **Review all eligible lenders** for best rates
6. **Check FOIR** to ensure affordability
7. **Improve credit score** for better rates

---

## 📞 Support

- **API Documentation:** http://localhost:8000/api/docs
- **Health Check:** http://localhost:8000/api/health
- **System Status:** http://localhost:8000/api/status

---

**Happy Testing! 🚀**
