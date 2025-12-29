"""
Production-Grade Data Models and Schemas for Indian Loan Platform
Author: Senior Full-Stack Engineer & Fintech System Architect
Compliance: RBI Guidelines, NBFC Standards, Indian Banking Regulations
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel, Field, validator, EmailStr
from decimal import Decimal


# ==================== ENUMERATIONS ====================

class Gender(str, Enum):
    MALE = "Male"
    FEMALE = "Female"
    OTHER = "Other"


class MaritalStatus(str, Enum):
    SINGLE = "Single"
    MARRIED = "Married"
    DIVORCED = "Divorced"
    WIDOWED = "Widowed"


class EmploymentType(str, Enum):
    SALARIED = "Salaried"
    SELF_EMPLOYED_PROFESSIONAL = "Self-Employed Professional"
    SELF_EMPLOYED_BUSINESS = "Self-Employed Business"
    PENSIONER = "Pensioner"
    UNEMPLOYED = "Unemployed"


class ResidenceType(str, Enum):
    OWNED = "Owned"
    RENTED = "Rented"
    PARENTAL = "Parental"
    COMPANY_PROVIDED = "Company Provided"


class LoanType(str, Enum):
    PERSONAL = "Personal Loan"
    HOME = "Home Loan"
    EDUCATION = "Education Loan"
    BUSINESS = "Business Loan"
    VEHICLE = "Vehicle Loan"
    GOLD = "Gold Loan"
    LAP = "Loan Against Property"
    SECURED = "Secured Loan"
    UNSECURED = "Unsecured Loan"


class LenderType(str, Enum):
    PUBLIC_BANK = "Public Sector Bank"
    PRIVATE_BANK = "Private Sector Bank"
    SMALL_FINANCE_BANK = "Small Finance Bank"
    NBFC = "NBFC"
    COOPERATIVE_BANK = "Cooperative Bank"


class RiskCategory(str, Enum):
    VERY_LOW = "Very Low Risk"
    LOW = "Low Risk"
    MEDIUM = "Medium Risk"
    HIGH = "High Risk"
    VERY_HIGH = "Very High Risk"


class DocumentType(str, Enum):
    PAN = "PAN Card"
    AADHAAR = "Aadhaar Card"
    PASSPORT = "Passport"
    DRIVING_LICENSE = "Driving License"
    VOTER_ID = "Voter ID"
    SALARY_SLIP = "Salary Slip"
    BANK_STATEMENT = "Bank Statement"
    ITR = "Income Tax Return"
    FORM_16 = "Form 16"
    BUSINESS_PROOF = "Business Proof"
    ADDRESS_PROOF = "Address Proof"
    PROPERTY_DOCUMENTS = "Property Documents"


# ==================== PERSONAL INFORMATION ====================

class PersonalInformation(BaseModel):
    """Complete personal information of the applicant"""
    
    full_name: str = Field(..., min_length=2, max_length=200)
    date_of_birth: date = Field(...)
    age: Optional[int] = Field(None, ge=18, le=100)
    gender: Gender
    marital_status: MaritalStatus
    number_of_dependents: int = Field(0, ge=0, le=20)
    father_name: str = Field(..., min_length=2, max_length=200)
    mother_name: str = Field(..., min_length=2, max_length=200)
    spouse_name: Optional[str] = Field(None, max_length=200)
    
    # Contact
    email: EmailStr
    mobile_number: str = Field(..., pattern=r'^[6-9]\d{9}$')
    alternate_mobile: Optional[str] = Field(None, pattern=r'^[6-9]\d{9}$')
    
    # Address
    current_address: str = Field(..., min_length=10, max_length=500)
    permanent_address: str = Field(..., min_length=10, max_length=500)
    city: str = Field(..., min_length=2, max_length=100)
    state: str = Field(..., min_length=2, max_length=100)
    pincode: str = Field(..., pattern=r'^\d{6}$')
    residence_type: ResidenceType
    years_at_current_address: float = Field(..., ge=0, le=100)
    
    @validator('age', always=True)
    def calculate_age(cls, v, values):
        if v is None and 'date_of_birth' in values:
            dob = values['date_of_birth']
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            return age
        return v


# ==================== KYC & IDENTITY VERIFICATION ====================

class KYCInformation(BaseModel):
    """KYC and Identity Verification Data"""
    
    pan_number: str = Field(..., pattern=r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$')
    aadhaar_number_masked: str = Field(..., pattern=r'^XXXX-XXXX-\d{4}$')
    aadhaar_verified: bool = False
    pan_verified: bool = False
    
    # Additional IDs
    passport_number: Optional[str] = None
    driving_license_number: Optional[str] = None
    voter_id_number: Optional[str] = None
    
    # Verification Status
    kyc_status: str = Field(default="Pending")  # Pending, Verified, Failed
    kyc_verification_date: Optional[datetime] = None
    e_kyc_done: bool = False


# ==================== EMPLOYMENT & INCOME ====================

class EmploymentInformation(BaseModel):
    """Employment and Income Details"""
    
    employment_type: EmploymentType
    
    # For Salaried
    employer_name: Optional[str] = Field(None, max_length=200)
    employer_category: Optional[str] = None  # MNC, PSU, Govt, Private Ltd, Proprietary
    job_title: Optional[str] = Field(None, max_length=200)
    years_with_current_employer: Optional[float] = Field(None, ge=0, le=60)
    total_work_experience: Optional[float] = Field(None, ge=0, le=60)
    office_email: Optional[EmailStr] = None
    office_phone: Optional[str] = None
    
    # For Self-Employed
    business_name: Optional[str] = Field(None, max_length=200)
    business_vintage: Optional[float] = Field(None, ge=0, le=100)
    business_type: Optional[str] = None  # Proprietorship, Partnership, Pvt Ltd, LLP
    gstin: Optional[str] = Field(None, pattern=r'^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}$')
    
    # Income Details
    monthly_gross_income: Decimal = Field(..., ge=0, decimal_places=2)
    monthly_net_income: Decimal = Field(..., ge=0, decimal_places=2)
    annual_income: Decimal = Field(..., ge=0, decimal_places=2)
    
    # Other Income Sources
    rental_income: Decimal = Field(0, ge=0, decimal_places=2)
    other_income: Decimal = Field(0, ge=0, decimal_places=2)
    spouse_income: Decimal = Field(0, ge=0, decimal_places=2)
    
    # Income Stability Indicators
    income_consistency_score: Optional[float] = Field(None, ge=0, le=100)
    salary_mode: Optional[str] = None  # Bank Transfer, Cash, Cheque


# ==================== CREDIT INFORMATION ====================

class CreditInformation(BaseModel):
    """Credit Bureau and Credit History Data"""
    
    # Bureau Score
    cibil_score: Optional[int] = Field(None, ge=300, le=900)
    experian_score: Optional[int] = Field(None, ge=300, le=900)
    equifax_score: Optional[int] = Field(None, ge=300, le=900)
    crif_highmark_score: Optional[int] = Field(None, ge=300, le=900)
    
    # Credit History
    credit_history_length_months: int = Field(0, ge=0)
    total_accounts: int = Field(0, ge=0)
    active_accounts: int = Field(0, ge=0)
    closed_accounts: int = Field(0, ge=0)
    
    # Loan Details
    total_existing_loans: int = Field(0, ge=0)
    total_credit_cards: int = Field(0, ge=0)
    total_outstanding_amount: Decimal = Field(0, ge=0, decimal_places=2)
    total_emi_obligations: Decimal = Field(0, ge=0, decimal_places=2)
    
    # Delinquency
    dpd_last_12_months: int = Field(0, ge=0)  # Days Past Due
    dpd_last_24_months: int = Field(0, ge=0)
    dpd_last_36_months: int = Field(0, ge=0)
    number_of_enquiries_last_3_months: int = Field(0, ge=0)
    number_of_enquiries_last_6_months: int = Field(0, ge=0)
    
    # Defaults & Write-offs
    has_written_off_accounts: bool = False
    has_settled_accounts: bool = False
    has_suit_filed: bool = False
    
    # Credit Utilization
    credit_card_utilization_ratio: float = Field(0, ge=0, le=100)
    
    # Behavioral Signals
    credit_mix_score: Optional[float] = Field(None, ge=0, le=100)
    repayment_history_score: Optional[float] = Field(None, ge=0, le=100)


# ==================== FINANCIAL ASSETS & LIABILITIES ====================

class FinancialProfile(BaseModel):
    """Assets, Liabilities, and Financial Health"""
    
    # Assets
    total_savings: Decimal = Field(0, ge=0, decimal_places=2)
    fixed_deposits: Decimal = Field(0, ge=0, decimal_places=2)
    mutual_funds: Decimal = Field(0, ge=0, decimal_places=2)
    stocks_equity: Decimal = Field(0, ge=0, decimal_places=2)
    property_value: Decimal = Field(0, ge=0, decimal_places=2)
    vehicle_value: Decimal = Field(0, ge=0, decimal_places=2)
    gold_value: Decimal = Field(0, ge=0, decimal_places=2)
    other_assets: Decimal = Field(0, ge=0, decimal_places=2)
    
    # Liabilities (excluding current application)
    home_loan_outstanding: Decimal = Field(0, ge=0, decimal_places=2)
    personal_loan_outstanding: Decimal = Field(0, ge=0, decimal_places=2)
    vehicle_loan_outstanding: Decimal = Field(0, ge=0, decimal_places=2)
    education_loan_outstanding: Decimal = Field(0, ge=0, decimal_places=2)
    other_loan_outstanding: Decimal = Field(0, ge=0, decimal_places=2)
    credit_card_outstanding: Decimal = Field(0, ge=0, decimal_places=2)
    
    # Calculated Ratios
    total_assets: Optional[Decimal] = None
    total_liabilities: Optional[Decimal] = None
    net_worth: Optional[Decimal] = None
    
    @validator('total_assets', always=True)
    def calculate_total_assets(cls, v, values):
        return sum([
            values.get('total_savings', 0),
            values.get('fixed_deposits', 0),
            values.get('mutual_funds', 0),
            values.get('stocks_equity', 0),
            values.get('property_value', 0),
            values.get('vehicle_value', 0),
            values.get('gold_value', 0),
            values.get('other_assets', 0)
        ])
    
    @validator('total_liabilities', always=True)
    def calculate_total_liabilities(cls, v, values):
        return sum([
            values.get('home_loan_outstanding', 0),
            values.get('personal_loan_outstanding', 0),
            values.get('vehicle_loan_outstanding', 0),
            values.get('education_loan_outstanding', 0),
            values.get('other_loan_outstanding', 0),
            values.get('credit_card_outstanding', 0)
        ])
    
    @validator('net_worth', always=True)
    def calculate_net_worth(cls, v, values):
        if 'total_assets' in values and 'total_liabilities' in values:
            return values['total_assets'] - values['total_liabilities']
        return 0


# ==================== BANKING & TRANSACTION DATA ====================

class BankingInformation(BaseModel):
    """Bank Account and Transaction Analysis"""
    
    primary_bank_name: str = Field(..., min_length=2, max_length=200)
    account_number_masked: str = Field(..., pattern=r'^XXXX-\d{4}$')
    ifsc_code: str = Field(..., pattern=r'^[A-Z]{4}0[A-Z0-9]{6}$')
    account_type: str  # Savings, Current
    account_vintage_months: int = Field(..., ge=0)
    
    # Banking Behavior (last 6 months analysis)
    average_monthly_balance: Decimal = Field(0, ge=0, decimal_places=2)
    average_quarterly_balance: Decimal = Field(0, ge=0, decimal_places=2)
    minimum_balance_maintained: Decimal = Field(0, ge=0, decimal_places=2)
    
    # Transaction Patterns
    number_of_salary_credits: int = Field(0, ge=0)
    number_of_bounced_transactions: int = Field(0, ge=0)
    number_of_emi_bounces: int = Field(0, ge=0)
    cheque_bounce_count: int = Field(0, ge=0)
    
    # Inflow/Outflow
    total_credits_last_6_months: Decimal = Field(0, ge=0, decimal_places=2)
    total_debits_last_6_months: Decimal = Field(0, ge=0, decimal_places=2)
    cash_deposit_frequency: int = Field(0, ge=0)
    
    # Banking Stability Score
    banking_stability_score: Optional[float] = Field(None, ge=0, le=100)
    salary_regularity_score: Optional[float] = Field(None, ge=0, le=100)


# ==================== DOCUMENT VERIFICATION ====================

class DocumentInformation(BaseModel):
    """Document Upload and Verification Status"""
    
    documents: List[Dict[str, Any]] = Field(default_factory=list)
    # Each document: {"type": DocumentType, "uploaded": bool, "verified": bool, "file_path": str}
    
    pan_card_uploaded: bool = False
    aadhaar_card_uploaded: bool = False
    salary_slips_uploaded: bool = False
    bank_statements_uploaded: bool = False
    itr_uploaded: bool = False
    
    document_verification_status: str = "Pending"  # Pending, Complete, Incomplete
    document_verification_score: Optional[float] = Field(None, ge=0, le=100)


# ==================== LOAN APPLICATION REQUEST ====================

class LoanApplicationRequest(BaseModel):
    """Complete Loan Application Request"""
    
    # Application Metadata
    application_id: Optional[str] = None
    application_date: datetime = Field(default_factory=datetime.now)
    
    # Loan Details
    loan_type: LoanType
    loan_amount_requested: Decimal = Field(..., gt=0, decimal_places=2)
    loan_tenure_months: int = Field(..., ge=6, le=360)
    loan_purpose: str = Field(..., min_length=10, max_length=500)
    
    # Applicant Information
    personal_info: PersonalInformation
    kyc_info: KYCInformation
    employment_info: EmploymentInformation
    credit_info: CreditInformation
    financial_profile: FinancialProfile
    banking_info: BankingInformation
    document_info: DocumentInformation
    
    # Co-applicant (if any)
    has_co_applicant: bool = False
    co_applicant_info: Optional[Dict[str, Any]] = None
    
    # Additional Preferences
    preferred_lenders: Optional[List[str]] = None
    preferred_tenure: Optional[int] = None
    max_acceptable_roi: Optional[float] = None


# ==================== LENDER INFORMATION ====================

class LenderProfile(BaseModel):
    """Bank/NBFC Lender Profile with Dynamic Rules"""
    
    lender_id: str
    lender_name: str
    lender_type: LenderType
    active: bool = True
    
    # Eligibility Criteria
    min_age: int = 21
    max_age: int = 65
    min_income_salaried: Decimal = Field(default=Decimal("15000"))
    min_income_self_employed: Decimal = Field(default=Decimal("25000"))
    min_cibil_score: int = 650
    
    # Loan Parameters
    min_loan_amount: Decimal
    max_loan_amount: Decimal
    min_tenure_months: int = 6
    max_tenure_months: int = 360
    
    # Interest Rates (per annum)
    base_interest_rate: float = 9.5
    min_interest_rate: float = 8.0
    max_interest_rate: float = 24.0
    
    # Risk-based Pricing
    interest_rate_by_cibil: Dict[str, float] = Field(default_factory=dict)
    # Example: {"750-900": 9.5, "700-749": 11.0, "650-699": 14.0}
    
    # Fees and Charges
    processing_fee_percentage: float = 1.5
    processing_fee_min: Decimal = Decimal("1000")
    processing_fee_max: Decimal = Decimal("50000")
    prepayment_charges: float = 2.0
    
    # FOIR and LTV
    max_foir: float = 0.50  # 50% max debt-to-income ratio
    max_ltv: float = 0.90  # 90% Loan-to-Value for secured loans
    
    # Approved Loan Types
    supported_loan_types: List[LoanType]
    
    # Additional Criteria
    requires_co_applicant_for_high_amount: bool = False
    high_amount_threshold: Decimal = Decimal("1000000")
    accepts_self_employed: bool = True
    requires_itr: bool = False
    min_business_vintage_months: int = 24


# ==================== PREDICTION OUTPUT ====================

class LoanEligibilityResult(BaseModel):
    """Single Lender Eligibility Result"""
    
    lender_id: str
    lender_name: str
    lender_type: LenderType
    
    # Eligibility
    is_eligible: bool
    approval_probability: float = Field(..., ge=0, le=100)
    confidence_score: float = Field(..., ge=0, le=100)
    
    # Sanction Details
    max_eligible_amount: Decimal = Field(..., ge=0, decimal_places=2)
    recommended_sanction_amount: Decimal = Field(..., ge=0, decimal_places=2)
    sanctioned_amount_range: Dict[str, Decimal]  # {"min": X, "max": Y}
    
    # Interest Rate
    estimated_interest_rate: float = Field(..., ge=0, le=50)
    interest_rate_range: Dict[str, float]  # {"min": X, "max": Y}
    
    # EMI Details
    emi_amount: Decimal = Field(..., ge=0, decimal_places=2)
    emi_schedule: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Tenure
    optimal_tenure_months: int
    tenure_options: List[int] = Field(default_factory=list)
    
    # Risk Assessment
    risk_category: RiskCategory
    risk_score: float = Field(..., ge=0, le=100)
    
    # FOIR and Ratios
    foir_ratio: float = Field(..., ge=0, le=1)
    dti_ratio: float = Field(..., ge=0, le=1)
    ltv_ratio: Optional[float] = Field(None, ge=0, le=1)
    
    # Fees
    processing_fee: Decimal = Field(..., ge=0, decimal_places=2)
    total_cost: Decimal = Field(..., ge=0, decimal_places=2)
    
    # Explainability
    approval_factors: List[str] = Field(default_factory=list)
    rejection_factors: List[str] = Field(default_factory=list)
    reason_codes: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    
    # Model Scores
    rule_based_score: float = Field(..., ge=0, le=100)
    ml_model_score: float = Field(..., ge=0, le=100)
    hybrid_score: float = Field(..., ge=0, le=100)


class ComprehensiveLoanPrediction(BaseModel):
    """Complete Loan Prediction Response"""
    
    # Application Reference
    application_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Overall Eligibility
    overall_eligible: bool
    total_eligible_lenders: int
    
    # Lender Results (sorted by approval probability)
    lender_results: List[LoanEligibilityResult]
    
    # Best Recommendations
    best_lender: Optional[LoanEligibilityResult] = None
    top_3_lenders: List[LoanEligibilityResult] = Field(default_factory=list)
    
    # Applicant Risk Profile
    applicant_risk_category: RiskCategory
    applicant_creditworthiness_score: float = Field(..., ge=0, le=100)
    
    # Aggregate Predictions
    average_interest_rate: float
    median_sanction_amount: Decimal
    best_interest_rate: float
    highest_sanction_amount: Decimal
    
    # Insights & Recommendations
    credit_score_improvement_tips: List[str] = Field(default_factory=list)
    eligibility_improvement_suggestions: List[str] = Field(default_factory=list)
    document_requirements: List[str] = Field(default_factory=list)
    
    # Future Eligibility Forecast
    future_eligibility_6_months: Optional[Dict[str, Any]] = None
    future_eligibility_12_months: Optional[Dict[str, Any]] = None
    
    # Compliance & Disclaimers
    compliance_disclaimer: str = "This is an indicative assessment. Final loan approval is subject to bank's credit policy and documentation."
    rbi_disclaimer: str = "Interest rates and terms are subject to RBI guidelines and individual lender policies."
    
    # Audit Trail
    prediction_model_version: str = "v1.0.0"
    prediction_timestamp: datetime = Field(default_factory=datetime.now)
    fraud_risk_flag: bool = False
    anomaly_detected: bool = False


# ==================== FRAUD & ANOMALY DETECTION ====================

class FraudDetectionResult(BaseModel):
    """Fraud and Anomaly Detection Output"""
    
    fraud_risk_score: float = Field(..., ge=0, le=100)
    fraud_risk_level: str  # Low, Medium, High, Critical
    is_fraudulent: bool = False
    
    anomaly_score: float = Field(..., ge=0, le=100)
    anomalies_detected: List[str] = Field(default_factory=list)
    
    red_flags: List[str] = Field(default_factory=list)
    verification_required: List[str] = Field(default_factory=list)
    
    kyc_mismatch: bool = False
    suspicious_patterns: List[str] = Field(default_factory=list)
    
    recommendation: str
    auto_reject: bool = False


# ==================== AUDIT LOG ====================

class AuditLog(BaseModel):
    """Audit Trail for Compliance"""
    
    log_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    application_id: str
    user_id: Optional[str] = None
    
    action: str  # ApplicationSubmitted, EligibilityChecked, LoanApproved, etc.
    module: str  # API, ML_Model, RulesEngine, FraudDetection, etc.
    
    request_data: Optional[Dict[str, Any]] = None
    response_data: Optional[Dict[str, Any]] = None
    
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    status: str  # Success, Failed, Warning
    error_message: Optional[str] = None
    
    compliance_flag: bool = False
    notes: Optional[str] = None
