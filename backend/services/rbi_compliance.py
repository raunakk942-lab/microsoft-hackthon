"""
RBI Compliance Engine and Dynamic Bank Rules
Implements RBI guidelines, FOIR calculations, and dynamic lender rules
"""

import logging
from typing import Dict, List, Tuple, Optional
from decimal import Decimal
from datetime import datetime
from backend.models.schemas import (
    LenderProfile, LenderType, LoanType, EmploymentType,
    LoanApplicationRequest, EmploymentInformation, CreditInformation
)

logger = logging.getLogger(__name__)


class RBIComplianceEngine:
    """
    RBI Compliance and Regulatory Rules Engine
    Implements:
    - RBI Master Directions on Lending
    - FOIR (Fixed Obligation to Income Ratio) calculations
    - LTV (Loan to Value) ratios
    - Income verification norms
    - Age-based lending limits
    """
    
    # RBI Guidelines (as of 2024-25)
    RBI_MAX_FOIR = 0.55  # 55% maximum FOIR
    RBI_MIN_AGE = 18
    RBI_MAX_AGE_AT_MATURITY = 70
    
    # LTV Ratios by loan type (RBI guidelines)
    LTV_RATIOS = {
        LoanType.HOME: {"up_to_30L": 0.90, "30L_to_75L": 0.80, "above_75L": 0.75},
        LoanType.VEHICLE: {"two_wheeler": 0.90, "four_wheeler": 0.80},
        LoanType.GOLD: 0.75,
        LoanType.LAP: 0.65,
        LoanType.EDUCATION: 1.00,  # 100% financing possible
        LoanType.PERSONAL: None,   # Unsecured
        LoanType.BUSINESS: None     # Based on business assessment
    }
    
    # Income multipliers by loan type
    INCOME_MULTIPLIERS = {
        LoanType.PERSONAL: {"min": 10, "max": 30},
        LoanType.HOME: {"min": 36, "max": 72},
        LoanType.VEHICLE: {"min": 12, "max": 24},
        LoanType.EDUCATION: {"min": 12, "max": 48},
        LoanType.BUSINESS: {"min": 20, "max": 40},
        LoanType.GOLD: {"min": 5, "max": 15},
        LoanType.LAP: {"min": 24, "max": 60}
    }
    
    def calculate_foir(
        self, 
        monthly_income: Decimal,
        existing_emi: Decimal,
        proposed_emi: Decimal,
        other_obligations: Decimal = Decimal(0)
    ) -> float:
        """
        Calculate FOIR (Fixed Obligation to Income Ratio)
        
        FOIR = (Total EMI Obligations + Proposed EMI) / Monthly Income
        
        Args:
            monthly_income: Net monthly income
            existing_emi: Existing loan EMIs
            proposed_emi: Proposed loan EMI
            other_obligations: Other financial obligations
            
        Returns:
            FOIR ratio (0 to 1)
        """
        if monthly_income <= 0:
            return 1.0  # Max FOIR if no income
        
        total_obligations = existing_emi + proposed_emi + other_obligations
        foir = float(total_obligations / monthly_income)
        
        return round(foir, 4)
    
    def calculate_dti_ratio(
        self,
        monthly_income: Decimal,
        total_debt: Decimal
    ) -> float:
        """
        Calculate DTI (Debt to Income) Ratio
        
        DTI = Total Outstanding Debt / Annual Income
        
        Args:
            monthly_income: Monthly income
            total_debt: Total outstanding debt
            
        Returns:
            DTI ratio
        """
        if monthly_income <= 0:
            return 100.0
        
        annual_income = monthly_income * 12
        dti = float(total_debt / annual_income)
        
        return round(dti, 4)
    
    def calculate_ltv_ratio(
        self,
        loan_amount: Decimal,
        asset_value: Decimal,
        loan_type: LoanType
    ) -> Tuple[float, float]:
        """
        Calculate LTV (Loan to Value) Ratio
        
        Args:
            loan_amount: Requested loan amount
            asset_value: Value of collateral/asset
            loan_type: Type of loan
            
        Returns:
            (actual_ltv, max_allowed_ltv)
        """
        if asset_value <= 0:
            return 1.0, 0.0
        
        actual_ltv = float(loan_amount / asset_value)
        
        # Get max allowed LTV from RBI guidelines
        max_ltv = self._get_max_ltv(loan_type, loan_amount)
        
        return round(actual_ltv, 4), max_ltv
    
    def _get_max_ltv(self, loan_type: LoanType, loan_amount: Decimal) -> float:
        """Get maximum allowed LTV based on RBI guidelines"""
        ltv_rules = self.LTV_RATIOS.get(loan_type)
        
        if ltv_rules is None:
            return 0.0  # Unsecured loan
        
        if loan_type == LoanType.HOME:
            if loan_amount <= 3000000:
                return ltv_rules["up_to_30L"]
            elif loan_amount <= 7500000:
                return ltv_rules["30L_to_75L"]
            else:
                return ltv_rules["above_75L"]
        
        if isinstance(ltv_rules, dict):
            return max(ltv_rules.values())
        
        return ltv_rules
    
    def validate_age_eligibility(
        self,
        current_age: int,
        loan_tenure_months: int
    ) -> Tuple[bool, str]:
        """
        Validate age eligibility as per RBI norms
        
        Args:
            current_age: Current age of applicant
            loan_tenure_months: Loan tenure in months
            
        Returns:
            (is_eligible, message)
        """
        if current_age < self.RBI_MIN_AGE:
            return False, f"Applicant must be at least {self.RBI_MIN_AGE} years old"
        
        age_at_maturity = current_age + (loan_tenure_months / 12)
        
        if age_at_maturity > self.RBI_MAX_AGE_AT_MATURITY:
            max_tenure = (self.RBI_MAX_AGE_AT_MATURITY - current_age) * 12
            return False, f"Age at loan maturity ({age_at_maturity:.0f}) exceeds limit. Max tenure: {max_tenure:.0f} months"
        
        return True, "Age eligibility satisfied"
    
    def calculate_maximum_eligible_loan(
        self,
        monthly_income: Decimal,
        existing_emi: Decimal,
        max_foir: float,
        interest_rate: float,
        tenure_months: int,
        loan_type: LoanType
    ) -> Decimal:
        """
        Calculate maximum eligible loan amount based on FOIR
        
        Args:
            monthly_income: Net monthly income
            existing_emi: Existing EMI obligations
            max_foir: Maximum allowed FOIR
            interest_rate: Interest rate per annum
            tenure_months: Loan tenure
            loan_type: Type of loan
            
        Returns:
            Maximum eligible loan amount
        """
        # Calculate available EMI capacity
        max_total_emi = monthly_income * Decimal(max_foir)
        available_emi = max_total_emi - existing_emi
        
        if available_emi <= 0:
            return Decimal(0)
        
        # Calculate loan amount from EMI using loan formula
        # EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        # where P = principal, r = monthly rate, n = tenure
        
        monthly_rate = interest_rate / (12 * 100)
        
        if monthly_rate == 0:
            loan_amount = available_emi * tenure_months
        else:
            numerator = (1 + monthly_rate) ** tenure_months - 1
            denominator = monthly_rate * (1 + monthly_rate) ** tenure_months
            loan_amount = available_emi * (numerator / denominator)
        
        # Apply income multiplier caps
        multiplier = self.INCOME_MULTIPLIERS.get(loan_type, {"min": 10, "max": 30})
        max_by_multiplier = monthly_income * multiplier["max"]
        
        return min(loan_amount, max_by_multiplier)
    
    def normalize_bureau_score(
        self,
        cibil: Optional[int],
        experian: Optional[int],
        equifax: Optional[int],
        crif: Optional[int]
    ) -> int:
        """
        Normalize bureau scores from different agencies
        
        Args:
            cibil, experian, equifax, crif: Bureau scores
            
        Returns:
            Normalized score (300-900)
        """
        scores = [s for s in [cibil, experian, equifax, crif] if s is not None]
        
        if not scores:
            return 0  # No score available
        
        # Take highest score (borrower-friendly approach)
        # In production: May use average or weighted average
        return max(scores)
    
    def check_rbi_compliance(
        self,
        application: LoanApplicationRequest,
        proposed_emi: Decimal,
        interest_rate: float
    ) -> Dict[str, any]:
        """
        Comprehensive RBI compliance check
        
        Args:
            application: Loan application
            proposed_emi: Proposed EMI
            interest_rate: Interest rate
            
        Returns:
            Compliance report
        """
        compliance_report = {
            "overall_compliant": True,
            "checks": {},
            "violations": [],
            "warnings": []
        }
        
        # 1. Age compliance
        age_eligible, age_msg = self.validate_age_eligibility(
            application.personal_info.age,
            application.loan_tenure_months
        )
        compliance_report["checks"]["age_eligibility"] = {
            "compliant": age_eligible,
            "message": age_msg
        }
        if not age_eligible:
            compliance_report["violations"].append(age_msg)
            compliance_report["overall_compliant"] = False
        
        # 2. FOIR compliance
        foir = self.calculate_foir(
            application.employment_info.monthly_net_income,
            application.credit_info.total_emi_obligations,
            proposed_emi
        )
        foir_compliant = foir <= self.RBI_MAX_FOIR
        compliance_report["checks"]["foir"] = {
            "compliant": foir_compliant,
            "actual_foir": foir,
            "max_foir": self.RBI_MAX_FOIR,
            "message": f"FOIR: {foir:.2%} ({'Compliant' if foir_compliant else 'Exceeds limit'})"
        }
        if not foir_compliant:
            compliance_report["violations"].append(f"FOIR {foir:.2%} exceeds RBI limit of {self.RBI_MAX_FOIR:.2%}")
            compliance_report["overall_compliant"] = False
        
        # 3. Interest rate reasonability check
        if interest_rate > 36:  # Usury concern
            compliance_report["warnings"].append(f"Interest rate {interest_rate}% is very high")
        
        # 4. Loan amount reasonability
        loan_amount = application.loan_amount_requested
        annual_income = application.employment_info.annual_income
        
        if loan_amount > annual_income * 10:
            compliance_report["warnings"].append("Loan amount > 10x annual income")
        
        return compliance_report


class DynamicBankRulesEngine:
    """
    Dynamic Bank Rules Engine
    Manages lender-specific eligibility rules without hard-coded approvals
    Supports real-time rule updates
    """
    
    def __init__(self):
        self.lender_database = self._initialize_lender_database()
        self.rbi_engine = RBIComplianceEngine()
    
    def _initialize_lender_database(self) -> List[LenderProfile]:
        """
        Initialize comprehensive lender database
        Covers: Public Banks, Private Banks, Small Finance Banks, NBFCs
        """
        lenders = []
        
        # PUBLIC SECTOR BANKS
        public_banks = [
            {
                "lender_id": "SBI001",
                "lender_name": "State Bank of India",
                "lender_type": LenderType.PUBLIC_BANK,
                "min_cibil_score": 650,
                "min_income_salaried": Decimal("15000"),
                "min_income_self_employed": Decimal("25000"),
                "min_loan_amount": Decimal("50000"),
                "max_loan_amount": Decimal("50000000"),
                "base_interest_rate": 9.5,
                "min_interest_rate": 8.40,
                "max_interest_rate": 15.0,
                "max_foir": 0.50,
                "supported_loan_types": [LoanType.HOME, LoanType.PERSONAL, LoanType.EDUCATION, LoanType.VEHICLE, LoanType.BUSINESS],
                "interest_rate_by_cibil": {"750-900": 9.5, "700-749": 10.5, "650-699": 12.5}
            },
            {
                "lender_id": "PNB001",
                "lender_name": "Punjab National Bank",
                "lender_type": LenderType.PUBLIC_BANK,
                "min_cibil_score": 640,
                "min_income_salaried": Decimal("15000"),
                "min_income_self_employed": Decimal("20000"),
                "min_loan_amount": Decimal("50000"),
                "max_loan_amount": Decimal("40000000"),
                "base_interest_rate": 9.75,
                "min_interest_rate": 8.60,
                "max_interest_rate": 16.0,
                "max_foir": 0.50,
                "supported_loan_types": [LoanType.HOME, LoanType.PERSONAL, LoanType.EDUCATION, LoanType.VEHICLE],
                "interest_rate_by_cibil": {"750-900": 9.75, "700-749": 11.0, "650-699": 13.0}
            },
            {
                "lender_id": "BOB001",
                "lender_name": "Bank of Baroda",
                "lender_type": LenderType.PUBLIC_BANK,
                "min_cibil_score": 650,
                "min_income_salaried": Decimal("20000"),
                "min_income_self_employed": Decimal("25000"),
                "min_loan_amount": Decimal("100000"),
                "max_loan_amount": Decimal("45000000"),
                "base_interest_rate": 9.60,
                "min_interest_rate": 8.50,
                "max_interest_rate": 15.5,
                "max_foir": 0.50,
                "supported_loan_types": [LoanType.HOME, LoanType.PERSONAL, LoanType.BUSINESS, LoanType.VEHICLE],
                "interest_rate_by_cibil": {"750-900": 9.60, "700-749": 10.75, "650-699": 12.75}
            }
        ]
        
        # PRIVATE SECTOR BANKS
        private_banks = [
            {
                "lender_id": "HDFC001",
                "lender_name": "HDFC Bank",
                "lender_type": LenderType.PRIVATE_BANK,
                "min_cibil_score": 700,
                "min_income_salaried": Decimal("25000"),
                "min_income_self_employed": Decimal("40000"),
                "min_loan_amount": Decimal("100000"),
                "max_loan_amount": Decimal("75000000"),
                "base_interest_rate": 10.5,
                "min_interest_rate": 9.50,
                "max_interest_rate": 18.0,
                "max_foir": 0.55,
                "supported_loan_types": [LoanType.HOME, LoanType.PERSONAL, LoanType.VEHICLE, LoanType.BUSINESS, LoanType.LAP],
                "interest_rate_by_cibil": {"750-900": 10.5, "700-749": 12.0, "650-699": 14.5}
            },
            {
                "lender_id": "ICICI001",
                "lender_name": "ICICI Bank",
                "lender_type": LenderType.PRIVATE_BANK,
                "min_cibil_score": 700,
                "min_income_salaried": Decimal("25000"),
                "min_income_self_employed": Decimal("40000"),
                "min_loan_amount": Decimal("100000"),
                "max_loan_amount": Decimal("70000000"),
                "base_interest_rate": 10.75,
                "min_interest_rate": 9.75,
                "max_interest_rate": 19.0,
                "max_foir": 0.55,
                "supported_loan_types": [LoanType.HOME, LoanType.PERSONAL, LoanType.VEHICLE, LoanType.EDUCATION, LoanType.LAP],
                "interest_rate_by_cibil": {"750-900": 10.75, "700-749": 12.25, "650-699": 15.0}
            },
            {
                "lender_id": "AXIS001",
                "lender_name": "Axis Bank",
                "lender_type": LenderType.PRIVATE_BANK,
                "min_cibil_score": 690,
                "min_income_salaried": Decimal("22000"),
                "min_income_self_employed": Decimal("35000"),
                "min_loan_amount": Decimal("75000"),
                "max_loan_amount": Decimal("60000000"),
                "base_interest_rate": 10.90,
                "min_interest_rate": 9.90,
                "max_interest_rate": 19.5,
                "max_foir": 0.55,
                "supported_loan_types": [LoanType.HOME, LoanType.PERSONAL, LoanType.VEHICLE, LoanType.BUSINESS],
                "interest_rate_by_cibil": {"750-900": 10.90, "700-749": 12.50, "650-699": 15.5}
            }
        ]
        
        # SMALL FINANCE BANKS
        small_finance_banks = [
            {
                "lender_id": "AUS001",
                "lender_name": "AU Small Finance Bank",
                "lender_type": LenderType.SMALL_FINANCE_BANK,
                "min_cibil_score": 675,
                "min_income_salaried": Decimal("18000"),
                "min_income_self_employed": Decimal("25000"),
                "min_loan_amount": Decimal("50000"),
                "max_loan_amount": Decimal("25000000"),
                "base_interest_rate": 11.5,
                "min_interest_rate": 10.5,
                "max_interest_rate": 20.0,
                "max_foir": 0.50,
                "supported_loan_types": [LoanType.PERSONAL, LoanType.VEHICLE, LoanType.BUSINESS, LoanType.HOME],
                "interest_rate_by_cibil": {"750-900": 11.5, "700-749": 13.0, "650-699": 16.0}
            },
            {
                "lender_id": "UJJ001",
                "lender_name": "Ujjivan Small Finance Bank",
                "lender_type": LenderType.SMALL_FINANCE_BANK,
                "min_cibil_score": 650,
                "min_income_salaried": Decimal("15000"),
                "min_income_self_employed": Decimal("20000"),
                "min_loan_amount": Decimal("25000"),
                "max_loan_amount": Decimal("15000000"),
                "base_interest_rate": 12.0,
                "min_interest_rate": 11.0,
                "max_interest_rate": 21.0,
                "max_foir": 0.50,
                "supported_loan_types": [LoanType.PERSONAL, LoanType.BUSINESS, LoanType.VEHICLE],
                "interest_rate_by_cibil": {"750-900": 12.0, "700-749": 14.0, "650-699": 17.0}
            }
        ]
        
        # NBFCs
        nbfcs = [
            {
                "lender_id": "BAJ001",
                "lender_name": "Bajaj Finserv",
                "lender_type": LenderType.NBFC,
                "min_cibil_score": 680,
                "min_income_salaried": Decimal("20000"),
                "min_income_self_employed": Decimal("30000"),
                "min_loan_amount": Decimal("50000"),
                "max_loan_amount": Decimal("35000000"),
                "base_interest_rate": 13.0,
                "min_interest_rate": 11.5,
                "max_interest_rate": 24.0,
                "max_foir": 0.55,
                "supported_loan_types": [LoanType.PERSONAL, LoanType.BUSINESS, LoanType.VEHICLE, LoanType.HOME],
                "interest_rate_by_cibil": {"750-900": 13.0, "700-749": 15.0, "650-699": 18.0}
            },
            {
                "lender_id": "TAT001",
                "lender_name": "Tata Capital",
                "lender_type": LenderType.NBFC,
                "min_cibil_score": 670,
                "min_income_salaried": Decimal("18000"),
                "min_income_self_employed": Decimal("25000"),
                "min_loan_amount": Decimal("50000"),
                "max_loan_amount": Decimal("30000000"),
                "base_interest_rate": 13.5,
                "min_interest_rate": 12.0,
                "max_interest_rate": 23.0,
                "max_foir": 0.55,
                "supported_loan_types": [LoanType.PERSONAL, LoanType.VEHICLE, LoanType.BUSINESS, LoanType.EDUCATION],
                "interest_rate_by_cibil": {"750-900": 13.5, "700-749": 15.5, "650-699": 18.5}
            },
            {
                "lender_id": "MUTH001",
                "lender_name": "Muthoot Finance",
                "lender_type": LenderType.NBFC,
                "min_cibil_score": 600,
                "min_income_salaried": Decimal("12000"),
                "min_income_self_employed": Decimal("15000"),
                "min_loan_amount": Decimal("10000"),
                "max_loan_amount": Decimal("10000000"),
                "base_interest_rate": 12.0,
                "min_interest_rate": 10.0,
                "max_interest_rate": 18.0,
                "max_foir": 0.50,
                "supported_loan_types": [LoanType.GOLD, LoanType.PERSONAL, LoanType.VEHICLE],
                "interest_rate_by_cibil": {"750-900": 12.0, "700-749": 13.5, "650-699": 15.0}
            }
        ]
        
        # Combine all lenders
        all_lenders_data = public_banks + private_banks + small_finance_banks + nbfcs
        
        # Create LenderProfile objects
        for lender_data in all_lenders_data:
            lenders.append(LenderProfile(**lender_data))
        
        return lenders
    
    def get_all_lenders(self) -> List[LenderProfile]:
        """Get all active lenders"""
        return [l for l in self.lender_database if l.active]
    
    def get_lenders_by_type(self, lender_type: LenderType) -> List[LenderProfile]:
        """Get lenders by type"""
        return [l for l in self.lender_database if l.lender_type == lender_type and l.active]
    
    def get_lenders_for_loan_type(self, loan_type: LoanType) -> List[LenderProfile]:
        """Get lenders supporting specific loan type"""
        return [l for l in self.lender_database if loan_type in l.supported_loan_types and l.active]
    
    def check_basic_eligibility(
        self,
        lender: LenderProfile,
        application: LoanApplicationRequest
    ) -> Tuple[bool, List[str]]:
        """
        Check basic eligibility against lender criteria
        
        Args:
            lender: Lender profile
            application: Loan application
            
        Returns:
            (is_eligible, rejection_reasons)
        """
        rejection_reasons = []
        
        # 1. Loan type support
        if application.loan_type not in lender.supported_loan_types:
            rejection_reasons.append(f"Loan type {application.loan_type.value} not supported")
        
        # 2. Age eligibility
        age = application.personal_info.age
        if age < lender.min_age or age > lender.max_age:
            rejection_reasons.append(f"Age {age} not within range {lender.min_age}-{lender.max_age}")
        
        # 3. Credit score
        cibil = self.rbi_engine.normalize_bureau_score(
            application.credit_info.cibil_score,
            application.credit_info.experian_score,
            application.credit_info.equifax_score,
            application.credit_info.crif_highmark_score
        )
        if cibil > 0 and cibil < lender.min_cibil_score:
            rejection_reasons.append(f"Credit score {cibil} below minimum {lender.min_cibil_score}")
        
        # 4. Income eligibility
        emp_type = application.employment_info.employment_type
        monthly_income = application.employment_info.monthly_net_income
        
        if emp_type == EmploymentType.SALARIED:
            if monthly_income < lender.min_income_salaried:
                rejection_reasons.append(f"Income ₹{monthly_income} below minimum ₹{lender.min_income_salaried}")
        else:
            if monthly_income < lender.min_income_self_employed:
                rejection_reasons.append(f"Income ₹{monthly_income} below minimum ₹{lender.min_income_self_employed}")
        
        # 5. Loan amount range
        loan_amount = application.loan_amount_requested
        if loan_amount < lender.min_loan_amount or loan_amount > lender.max_loan_amount:
            rejection_reasons.append(f"Loan amount ₹{loan_amount} outside range ₹{lender.min_loan_amount}-₹{lender.max_loan_amount}")
        
        # 6. Self-employed acceptance
        if not lender.accepts_self_employed and emp_type != EmploymentType.SALARIED:
            rejection_reasons.append("Self-employed applicants not accepted")
        
        # 7. Business vintage for self-employed
        if emp_type in [EmploymentType.SELF_EMPLOYED_BUSINESS, EmploymentType.SELF_EMPLOYED_PROFESSIONAL]:
            if application.employment_info.business_vintage:
                vintage_months = application.employment_info.business_vintage * 12
                if vintage_months < lender.min_business_vintage_months:
                    rejection_reasons.append(f"Business vintage {vintage_months} months below minimum {lender.min_business_vintage_months}")
        
        is_eligible = len(rejection_reasons) == 0
        
        return is_eligible, rejection_reasons
    
    def determine_interest_rate(
        self,
        lender: LenderProfile,
        cibil_score: int,
        employment_type: EmploymentType,
        loan_type: LoanType
    ) -> float:
        """
        Determine interest rate based on credit score and risk factors
        
        Args:
            lender: Lender profile
            cibil_score: Credit score
            employment_type: Employment type
            loan_type: Loan type
            
        Returns:
            Interest rate (per annum)
        """
        # Base rate from CIBIL score
        base_rate = lender.base_interest_rate
        
        # Apply CIBIL-based pricing
        for score_range, rate in lender.interest_rate_by_cibil.items():
            min_score, max_score = map(int, score_range.split('-'))
            if min_score <= cibil_score <= max_score:
                base_rate = rate
                break
        
        # Adjustments
        # Self-employed: +0.5% to +1.5%
        if employment_type != EmploymentType.SALARIED:
            base_rate += 0.75
        
        # Loan type adjustments
        if loan_type == LoanType.PERSONAL:
            base_rate += 0.5  # Higher risk
        elif loan_type == LoanType.EDUCATION:
            base_rate -= 0.5  # Priority sector
        
        # Ensure within lender's range
        final_rate = max(lender.min_interest_rate, min(base_rate, lender.max_interest_rate))
        
        return round(final_rate, 2)


# Singleton instances
rbi_compliance_engine = RBIComplianceEngine()
bank_rules_engine = DynamicBankRulesEngine()
