"""
Fraud Detection and Anomaly Detection Service
Advanced rule-based and ML-based fraud detection for loan applications
"""

import logging
from typing import Dict, List, Tuple
from datetime import datetime, date, timedelta
from decimal import Decimal
from backend.models.schemas import (
    LoanApplicationRequest, FraudDetectionResult,
    PersonalInformation, EmploymentInformation,
    CreditInformation, BankingInformation, FinancialProfile
)
import numpy as np

logger = logging.getLogger(__name__)


class FraudDetectionEngine:
    """
    Comprehensive Fraud Detection and Anomaly Detection Engine
    Implements multiple fraud detection strategies:
    1. Rule-based detection
    2. Pattern-based anomaly detection
    3. Behavioral analysis
    4. Document verification checks
    5. Cross-reference validation
    """
    
    # Risk thresholds
    HIGH_RISK_THRESHOLD = 70
    MEDIUM_RISK_THRESHOLD = 40
    
    # Fraud patterns
    FRAUD_PATTERNS = {
        "synthetic_identity": ["multiple_recent_accounts", "no_credit_history", "high_income_claim"],
        "income_inflation": ["income_mismatch", "irregular_deposits", "cash_heavy"],
        "identity_theft": ["kyc_mismatch", "multiple_applications", "suspicious_documents"],
        "bust_out": ["rapid_credit_utilization", "recent_account_opening", "high_enquiries"]
    }
    
    def __init__(self):
        self.fraud_history = {}  # In production: Use database
        self.blacklist = set()    # In production: Use centralized blacklist
    
    def detect_fraud(self, application: LoanApplicationRequest) -> FraudDetectionResult:
        """
        Comprehensive fraud detection analysis
        
        Args:
            application: Complete loan application
            
        Returns:
            FraudDetectionResult with fraud score and details
        """
        try:
            fraud_scores = []
            red_flags = []
            anomalies = []
            verification_required = []
            suspicious_patterns = []
            
            # 1. Identity Fraud Checks
            identity_score, identity_flags = self._check_identity_fraud(
                application.personal_info, 
                application.kyc_info
            )
            fraud_scores.append(identity_score)
            red_flags.extend(identity_flags)
            
            # 2. Income Fraud Checks
            income_score, income_flags = self._check_income_fraud(
                application.employment_info,
                application.banking_info,
                application.financial_profile
            )
            fraud_scores.append(income_score)
            red_flags.extend(income_flags)
            
            # 3. Credit Fraud Checks
            credit_score, credit_flags = self._check_credit_fraud(
                application.credit_info
            )
            fraud_scores.append(credit_score)
            red_flags.extend(credit_flags)
            
            # 4. Banking Behavior Anomalies
            banking_score, banking_anomalies = self._check_banking_anomalies(
                application.banking_info
            )
            fraud_scores.append(banking_score)
            anomalies.extend(banking_anomalies)
            
            # 5. Application Pattern Analysis
            pattern_score, pattern_flags = self._check_application_patterns(
                application
            )
            fraud_scores.append(pattern_score)
            suspicious_patterns.extend(pattern_flags)
            
            # 6. Document Verification Checks
            doc_score, doc_flags = self._check_document_anomalies(
                application.document_info
            )
            fraud_scores.append(doc_score)
            verification_required.extend(doc_flags)
            
            # 7. Cross-Reference Validation
            cross_score, cross_flags = self._check_cross_references(
                application
            )
            fraud_scores.append(cross_score)
            red_flags.extend(cross_flags)
            
            # Calculate overall fraud risk score (weighted average)
            weights = [0.20, 0.20, 0.15, 0.15, 0.15, 0.10, 0.05]
            overall_fraud_score = sum(s * w for s, w in zip(fraud_scores, weights))
            
            # Determine fraud risk level
            if overall_fraud_score >= self.HIGH_RISK_THRESHOLD:
                fraud_risk_level = "Critical"
                is_fraudulent = True
                auto_reject = True
            elif overall_fraud_score >= self.MEDIUM_RISK_THRESHOLD:
                fraud_risk_level = "High"
                is_fraudulent = False
                auto_reject = False
            elif overall_fraud_score >= 20:
                fraud_risk_level = "Medium"
                is_fraudulent = False
                auto_reject = False
            else:
                fraud_risk_level = "Low"
                is_fraudulent = False
                auto_reject = False
            
            # Calculate anomaly score
            anomaly_score = self._calculate_anomaly_score(application)
            
            # Generate recommendation
            recommendation = self._generate_fraud_recommendation(
                overall_fraud_score,
                fraud_risk_level,
                len(red_flags),
                len(anomalies)
            )
            
            # Check for KYC mismatch
            kyc_mismatch = self._detect_kyc_mismatch(application)
            
            return FraudDetectionResult(
                fraud_risk_score=round(overall_fraud_score, 2),
                fraud_risk_level=fraud_risk_level,
                is_fraudulent=is_fraudulent,
                anomaly_score=round(anomaly_score, 2),
                anomalies_detected=list(set(anomalies)),
                red_flags=list(set(red_flags)),
                verification_required=list(set(verification_required)),
                kyc_mismatch=kyc_mismatch,
                suspicious_patterns=list(set(suspicious_patterns)),
                recommendation=recommendation,
                auto_reject=auto_reject
            )
            
        except Exception as e:
            logger.error(f"Fraud detection error: {str(e)}")
            return FraudDetectionResult(
                fraud_risk_score=50.0,
                fraud_risk_level="Unknown",
                is_fraudulent=False,
                anomaly_score=0.0,
                anomalies_detected=["Error in fraud detection"],
                red_flags=[],
                verification_required=["Manual review required"],
                kyc_mismatch=False,
                suspicious_patterns=[],
                recommendation="System error - Manual review required",
                auto_reject=False
            )
    
    def _check_identity_fraud(
        self, 
        personal_info: PersonalInformation,
        kyc_info: any
    ) -> Tuple[float, List[str]]:
        """Check for identity-related fraud"""
        score = 0.0
        flags = []
        
        # Check age anomalies
        if personal_info.age < 21 or personal_info.age > 70:
            score += 15
            flags.append("Age outside typical lending range")
        
        # Check if PAN/Aadhaar verified
        if not kyc_info.pan_verified:
            score += 25
            flags.append("PAN not verified")
        
        if not kyc_info.aadhaar_verified:
            score += 25
            flags.append("Aadhaar not verified")
        
        # Check mobile number pattern (repeated digits, sequential)
        mobile = personal_info.mobile_number
        if self._is_suspicious_mobile(mobile):
            score += 10
            flags.append("Suspicious mobile number pattern")
        
        # Check email domain (disposable email services)
        if self._is_disposable_email(personal_info.email):
            score += 15
            flags.append("Disposable email address detected")
        
        # Check address consistency
        if personal_info.years_at_current_address < 0.5:
            score += 10
            flags.append("Very recent address change")
        
        return min(score, 100), flags
    
    def _check_income_fraud(
        self,
        employment_info: EmploymentInformation,
        banking_info: BankingInformation,
        financial_profile: FinancialProfile
    ) -> Tuple[float, List[str]]:
        """Check for income inflation and employment fraud"""
        score = 0.0
        flags = []
        
        # Check income vs banking behavior mismatch
        claimed_monthly_income = float(employment_info.monthly_net_income)
        avg_bank_balance = float(banking_info.average_monthly_balance)
        
        if claimed_monthly_income > avg_bank_balance * 5:
            score += 30
            flags.append("Claimed income significantly higher than banking behavior")
        
        # Check salary credits vs claimed income
        if banking_info.number_of_salary_credits < 3:
            score += 20
            flags.append("Insufficient salary credit history")
        
        # Check income consistency
        if employment_info.income_consistency_score and employment_info.income_consistency_score < 50:
            score += 15
            flags.append("Inconsistent income pattern")
        
        # Check employment tenure
        if employment_info.employment_type.value == "Salaried":
            if employment_info.years_with_current_employer and employment_info.years_with_current_employer < 0.5:
                score += 15
                flags.append("Very recent job change")
        
        # Check for self-employed without proper documentation
        if employment_info.employment_type.value in ["Self-Employed Professional", "Self-Employed Business"]:
            if not employment_info.gstin and claimed_monthly_income > 100000:
                score += 25
                flags.append("High income self-employed without GSTIN")
        
        # Check cash deposit frequency (money laundering indicator)
        if banking_info.cash_deposit_frequency > 10:
            score += 20
            flags.append("High frequency cash deposits")
        
        return min(score, 100), flags
    
    def _check_credit_fraud(self, credit_info: CreditInformation) -> Tuple[float, List[str]]:
        """Check for credit-related fraud patterns"""
        score = 0.0
        flags = []
        
        # Check for multiple recent enquiries (credit shopping or fraud)
        if credit_info.number_of_enquiries_last_3_months > 5:
            score += 25
            flags.append("Excessive credit enquiries in last 3 months")
        
        # Check for thin file (synthetic identity indicator)
        if credit_info.credit_history_length_months < 12:
            if credit_info.total_accounts > 5:
                score += 30
                flags.append("Thin credit file with multiple accounts (synthetic identity risk)")
        
        # Check for recent defaults/write-offs
        if credit_info.has_written_off_accounts:
            score += 40
            flags.append("Written-off accounts in credit history")
        
        if credit_info.has_settled_accounts:
            score += 25
            flags.append("Settled accounts in credit history")
        
        # Check DPD (Days Past Due) patterns
        if credit_info.dpd_last_12_months > 90:
            score += 35
            flags.append("Severe delinquency in last 12 months")
        
        # Check credit utilization (bust-out pattern)
        if credit_info.credit_card_utilization_ratio > 90:
            score += 20
            flags.append("Extremely high credit utilization")
        
        # Check for suit filed
        if credit_info.has_suit_filed:
            score += 50
            flags.append("Legal suit filed - high risk")
        
        return min(score, 100), flags
    
    def _check_banking_anomalies(self, banking_info: BankingInformation) -> Tuple[float, List[str]]:
        """Detect banking behavior anomalies"""
        score = 0.0
        anomalies = []
        
        # Check account vintage
        if banking_info.account_vintage_months < 6:
            score += 20
            anomalies.append("Very new bank account")
        
        # Check bounced transactions
        if banking_info.number_of_bounced_transactions > 2:
            score += 25
            anomalies.append("Multiple bounced transactions")
        
        if banking_info.number_of_emi_bounces > 1:
            score += 30
            anomalies.append("EMI bounces detected")
        
        if banking_info.cheque_bounce_count > 0:
            score += 20
            anomalies.append("Cheque bounces detected")
        
        # Check balance patterns
        if banking_info.minimum_balance_maintained < 1000:
            score += 10
            anomalies.append("Very low minimum balance maintained")
        
        # Check transaction volume mismatch
        total_credits = float(banking_info.total_credits_last_6_months)
        total_debits = float(banking_info.total_debits_last_6_months)
        
        if total_debits > total_credits * 1.5:
            score += 15
            anomalies.append("Debits significantly exceed credits")
        
        return min(score, 100), anomalies
    
    def _check_application_patterns(self, application: LoanApplicationRequest) -> Tuple[float, List[str]]:
        """Check for suspicious application patterns"""
        score = 0.0
        patterns = []
        
        # Check loan amount vs income ratio
        loan_amount = float(application.loan_amount_requested)
        annual_income = float(application.employment_info.annual_income)
        
        if loan_amount > annual_income * 5:
            score += 20
            patterns.append("Loan amount disproportionately high compared to income")
        
        # Check if personal loan > 10 lakhs with low CIBIL
        if application.loan_type.value == "Personal Loan":
            if loan_amount > 1000000:
                cibil = application.credit_info.cibil_score or 0
                if cibil < 700:
                    score += 30
                    patterns.append("High personal loan amount with low credit score")
        
        # Check co-applicant patterns
        if application.has_co_applicant and not application.co_applicant_info:
            score += 15
            patterns.append("Co-applicant declared but no information provided")
        
        # Check tenure vs loan type appropriateness
        if application.loan_type.value == "Personal Loan" and application.loan_tenure_months > 84:
            score += 10
            patterns.append("Unusually long tenure for personal loan")
        
        return min(score, 100), patterns
    
    def _check_document_anomalies(self, document_info: any) -> Tuple[float, List[str]]:
        """Check for document-related issues"""
        score = 0.0
        flags = []
        
        # Check if mandatory documents uploaded
        if not document_info.pan_card_uploaded:
            score += 30
            flags.append("PAN card not uploaded")
        
        if not document_info.aadhaar_card_uploaded:
            score += 30
            flags.append("Aadhaar card not uploaded")
        
        if not document_info.bank_statements_uploaded:
            score += 25
            flags.append("Bank statements not uploaded")
        
        # Check document verification score
        if document_info.document_verification_score:
            if document_info.document_verification_score < 50:
                score += 20
                flags.append("Low document verification score")
        
        return min(score, 100), flags
    
    def _check_cross_references(self, application: LoanApplicationRequest) -> Tuple[float, List[str]]:
        """Cross-reference validation across different data points"""
        score = 0.0
        flags = []
        
        # Check PAN vs banking info consistency
        # In production: Verify PAN name matches bank account name
        
        # Check mobile number across different sections
        personal_mobile = application.personal_info.mobile_number
        alternate_mobile = application.personal_info.alternate_mobile
        
        if alternate_mobile and personal_mobile == alternate_mobile:
            score += 5
            flags.append("Primary and alternate mobile numbers are same")
        
        # Check address consistency
        current_addr = application.personal_info.current_address.lower()
        permanent_addr = application.personal_info.permanent_address.lower()
        
        # If addresses are exactly same but years at current address < 2
        if current_addr != permanent_addr:
            if application.personal_info.years_at_current_address < 1:
                score += 10
                flags.append("Recent address change - verify current address")
        
        # Check income vs assets consistency
        annual_income = float(application.employment_info.annual_income)
        total_assets = float(application.financial_profile.total_assets or 0)
        
        if total_assets > annual_income * 20:
            # Assets too high compared to income (possible fraud)
            score += 15
            flags.append("Assets disproportionately high compared to income")
        
        return min(score, 100), flags
    
    def _calculate_anomaly_score(self, application: LoanApplicationRequest) -> float:
        """Calculate overall anomaly score using statistical methods"""
        anomaly_score = 0.0
        
        # Statistical anomaly detection on numerical fields
        # Age anomaly
        age = application.personal_info.age
        age_z_score = abs((age - 35) / 10)  # Mean 35, SD 10
        if age_z_score > 2:
            anomaly_score += 15
        
        # Income anomaly
        income = float(application.employment_info.monthly_net_income)
        income_z_score = abs((income - 50000) / 30000)  # Mean 50k, SD 30k
        if income_z_score > 3:
            anomaly_score += 20
        
        # Loan amount anomaly
        loan_amount = float(application.loan_amount_requested)
        loan_z_score = abs((loan_amount - 500000) / 400000)  # Mean 5L, SD 4L
        if loan_z_score > 3:
            anomaly_score += 15
        
        return min(anomaly_score, 100)
    
    def _detect_kyc_mismatch(self, application: LoanApplicationRequest) -> bool:
        """Detect KYC data mismatches"""
        # Check if PAN name and application name match
        # In production: Use fuzzy matching algorithms
        
        # Check if Aadhaar mobile and application mobile match
        # This requires Aadhaar OTP verification
        
        return False  # Placeholder
    
    def _is_suspicious_mobile(self, mobile: str) -> bool:
        """Check if mobile number has suspicious patterns"""
        # Check for repeated digits (e.g., 9999999999)
        if len(set(mobile)) <= 3:
            return True
        
        # Check for sequential digits (e.g., 9876543210)
        if mobile in ['9876543210', '0123456789', '1234567890']:
            return True
        
        return False
    
    def _is_disposable_email(self, email: str) -> bool:
        """Check if email is from disposable email service"""
        disposable_domains = [
            'tempmail.com', 'guerrillamail.com', '10minutemail.com',
            'throwaway.email', 'mailinator.com', 'trashmail.com'
        ]
        
        email_domain = email.split('@')[1].lower()
        return email_domain in disposable_domains
    
    def _generate_fraud_recommendation(
        self, 
        fraud_score: float,
        risk_level: str,
        num_red_flags: int,
        num_anomalies: int
    ) -> str:
        """Generate fraud detection recommendation"""
        if risk_level == "Critical":
            return "REJECT - Critical fraud risk detected. Do not process application."
        elif risk_level == "High":
            return "MANUAL_REVIEW - High fraud risk. Require additional verification and documentation."
        elif risk_level == "Medium":
            return "ENHANCED_VERIFICATION - Medium risk. Proceed with enhanced due diligence."
        elif num_red_flags > 0 or num_anomalies > 0:
            return "STANDARD_VERIFICATION - Low risk. Proceed with standard verification."
        else:
            return "APPROVED - Low fraud risk. Normal processing."


# Singleton instance
fraud_detector = FraudDetectionEngine()
