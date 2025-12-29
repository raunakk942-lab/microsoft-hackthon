"""
Comprehensive Loan Eligibility and Sanction Prediction Engine
Integrates all components: RBI rules, ML models, fraud detection, risk assessment
"""

import logging
from typing import List, Dict, Tuple, Optional
from decimal import Decimal
from datetime import datetime
import math

from backend.models.schemas import (
    LoanApplicationRequest, LoanEligibilityResult, ComprehensiveLoanPrediction,
    RiskCategory, LenderProfile, LoanType
)
from backend.services.rbi_compliance import rbi_compliance_engine, bank_rules_engine
from backend.services.ml_engine import ml_credit_engine
from backend.services.fraud_detection import fraud_detector
from backend.services.kyc_validator import kyc_validator

logger = logging.getLogger(__name__)


class LoanEligibilityEngine:
    """
    Master Loan Eligibility and Sanction Prediction Engine
    Orchestrates all services to provide comprehensive loan predictions
    """
    
    def __init__(self):
        self.rbi_engine = rbi_compliance_engine
        self.bank_rules = bank_rules_engine
        self.ml_engine = ml_credit_engine
        self.fraud_detector = fraud_detector
        self.kyc_validator = kyc_validator
    
    def predict_comprehensive_eligibility(
        self,
        application: LoanApplicationRequest
    ) -> ComprehensiveLoanPrediction:
        """
        Comprehensive loan eligibility prediction across all lenders
        
        Args:
            application: Complete loan application
            
        Returns:
            ComprehensiveLoanPrediction with detailed results
        """
        try:
            # Generate application ID
            application_id = self._generate_application_id()
            application.application_id = application_id
            
            logger.info(f"Processing application {application_id}")
            
            # 1. KYC Verification
            kyc_valid, kyc_report = self.kyc_validator.comprehensive_kyc_verification(
                application.personal_info,
                application.kyc_info
            )
            
            if not kyc_valid:
                return self._create_kyc_failed_response(application_id, kyc_report)
            
            # 2. Fraud Detection
            fraud_result = self.fraud_detector.detect_fraud(application)
            
            if fraud_result.auto_reject:
                return self._create_fraud_rejected_response(application_id, fraud_result)
            
            # 3. Normalize credit score
            normalized_cibil = self.rbi_engine.normalize_bureau_score(
                application.credit_info.cibil_score,
                application.credit_info.experian_score,
                application.credit_info.equifax_score,
                application.credit_info.crif_highmark_score
            )
            
            # 4. Calculate applicant creditworthiness
            applicant_creditworthiness = self._calculate_applicant_creditworthiness(
                application, normalized_cibil
            )
            
            # 5. Determine applicant risk category
            applicant_risk = self._determine_risk_category(
                applicant_creditworthiness, 
                fraud_result.fraud_risk_score
            )
            
            # 6. Get eligible lenders for loan type
            candidate_lenders = self.bank_rules.get_lenders_for_loan_type(application.loan_type)
            
            if not candidate_lenders:
                return self._create_no_lenders_response(application_id)
            
            # 7. Evaluate each lender
            lender_results = []
            
            for lender in candidate_lenders:
                result = self._evaluate_lender_eligibility(
                    application, lender, normalized_cibil, applicant_creditworthiness
                )
                lender_results.append(result)
            
            # 8. Sort by approval probability
            lender_results.sort(key=lambda x: x.approval_probability, reverse=True)
            
            # 9. Filter eligible lenders
            eligible_lenders = [r for r in lender_results if r.is_eligible]
            
            # 10. Generate comprehensive prediction
            prediction = self._generate_comprehensive_prediction(
                application_id,
                application,
                lender_results,
                eligible_lenders,
                applicant_risk,
                applicant_creditworthiness,
                fraud_result
            )
            
            return prediction
            
        except Exception as e:
            logger.error(f"Eligibility prediction error: {str(e)}", exc_info=True)
            return self._create_error_response(str(e))
    
    def _evaluate_lender_eligibility(
        self,
        application: LoanApplicationRequest,
        lender: LenderProfile,
        normalized_cibil: int,
        applicant_creditworthiness: float
    ) -> LoanEligibilityResult:
        """
        Evaluate eligibility for a specific lender
        
        Args:
            application: Loan application
            lender: Lender profile
            normalized_cibil: Normalized credit score
            applicant_creditworthiness: Applicant's overall creditworthiness score
            
        Returns:
            LoanEligibilityResult for the lender
        """
        try:
            # 1. Basic eligibility check
            is_basic_eligible, rejection_reasons = self.bank_rules.check_basic_eligibility(
                lender, application
            )
            
            # 2. Determine interest rate
            interest_rate = self.bank_rules.determine_interest_rate(
                lender,
                normalized_cibil,
                application.employment_info.employment_type,
                application.loan_type
            )
            
            # 3. Calculate EMI
            loan_amount = application.loan_amount_requested
            tenure_months = application.loan_tenure_months
            monthly_emi = self._calculate_emi(loan_amount, interest_rate, tenure_months)
            
            # 4. Calculate FOIR
            foir = self.rbi_engine.calculate_foir(
                application.employment_info.monthly_net_income,
                application.credit_info.total_emi_obligations,
                monthly_emi
            )
            
            # 5. Check FOIR compliance
            foir_compliant = foir <= lender.max_foir
            
            if not foir_compliant:
                rejection_reasons.append(f"FOIR {foir:.2%} exceeds lender limit {lender.max_foir:.2%}")
            
            # 6. Calculate DTI
            dti = self.rbi_engine.calculate_dti_ratio(
                application.employment_info.monthly_net_income,
                application.credit_info.total_outstanding_amount + loan_amount
            )
            
            # 7. Calculate maximum eligible loan amount
            max_eligible_amount = self.rbi_engine.calculate_maximum_eligible_loan(
                application.employment_info.monthly_net_income,
                application.credit_info.total_emi_obligations,
                lender.max_foir,
                interest_rate,
                tenure_months,
                application.loan_type
            )
            
            # 8. Rule-based approval score
            rule_based_score = self._calculate_rule_based_score(
                application, lender, normalized_cibil, foir, dti
            )
            
            # 9. ML model score
            ml_approval_prob, model_scores, feature_importance = self.ml_engine.predict_approval_probability(
                application, model_type='ensemble'
            )
            
            # 10. Hybrid score (50% rule-based, 50% ML)
            hybrid_score = (rule_based_score * 0.5) + (ml_approval_prob * 0.5)
            
            # 11. Determine eligibility
            is_eligible = (
                is_basic_eligible and
                foir_compliant and
                hybrid_score >= 40 and  # Minimum threshold
                max_eligible_amount >= lender.min_loan_amount
            )
            
            # 12. Determine approval probability
            if is_eligible:
                if hybrid_score >= 80:
                    approval_probability = min(95, hybrid_score)
                elif hybrid_score >= 60:
                    approval_probability = hybrid_score
                else:
                    approval_probability = max(40, hybrid_score)
            else:
                approval_probability = min(40, hybrid_score)
            
            # 13. Determine recommended sanction amount
            if is_eligible:
                recommended_sanction = min(
                    loan_amount,
                    max_eligible_amount * Decimal("0.85")  # 85% of max eligible
                )
                sanction_range = {
                    "min": max(lender.min_loan_amount, max_eligible_amount * Decimal("0.60")),
                    "max": min(loan_amount, max_eligible_amount)
                }
            else:
                recommended_sanction = Decimal(0)
                max_eligible_amount = Decimal(0)
                sanction_range = {"min": Decimal(0), "max": Decimal(0)}
            
            # 14. Determine risk category
            risk_category = self._determine_lender_risk_category(
                normalized_cibil, foir, dti, hybrid_score
            )
            
            # 15. Calculate risk score
            risk_score = self._calculate_risk_score(
                normalized_cibil, foir, dti, 
                application.credit_info.dpd_last_12_months
            )
            
            # 16. Calculate processing fee
            processing_fee = self._calculate_processing_fee(
                recommended_sanction if is_eligible else Decimal(0),
                lender
            )
            
            # 17. Calculate total cost
            total_cost = (monthly_emi * tenure_months) if is_eligible else Decimal(0)
            
            # 18. Generate EMI schedule
            emi_schedule = self._generate_emi_schedule(
                recommended_sanction if is_eligible else Decimal(0),
                interest_rate,
                tenure_months
            ) if is_eligible else []
            
            # 19. Determine optimal tenure
            optimal_tenure = self._determine_optimal_tenure(
                application, lender, interest_rate
            )
            
            # 20. Generate tenure options
            tenure_options = self._generate_tenure_options(
                application.loan_type, lender
            )
            
            # 21. Calculate LTV if applicable
            ltv_ratio = None
            if application.loan_type in [LoanType.HOME, LoanType.VEHICLE, LoanType.LAP, LoanType.GOLD]:
                # For secured loans - would need asset value from application
                ltv_ratio = 0.0  # Placeholder
            
            # 22. Generate approval/rejection factors
            approval_factors, reason_codes = self._generate_approval_factors(
                application, normalized_cibil, foir, dti, is_eligible
            )
            
            # 23. Generate recommendations
            recommendations = self._generate_recommendations(
                application, lender, is_eligible, max_eligible_amount, loan_amount
            )
            
            # 24. Get ML explanations
            features = self.ml_engine.extract_features(application)
            ml_explanations = self.ml_engine.get_model_explanation(features, ml_approval_prob)
            approval_factors.extend(ml_explanations)
            
            # 25. Build result
            return LoanEligibilityResult(
                lender_id=lender.lender_id,
                lender_name=lender.lender_name,
                lender_type=lender.lender_type,
                is_eligible=is_eligible,
                approval_probability=round(approval_probability, 2),
                confidence_score=round(hybrid_score, 2),
                max_eligible_amount=max_eligible_amount,
                recommended_sanction_amount=recommended_sanction,
                sanctioned_amount_range=sanction_range,
                estimated_interest_rate=interest_rate,
                interest_rate_range={
                    "min": lender.min_interest_rate,
                    "max": lender.max_interest_rate
                },
                emi_amount=monthly_emi if is_eligible else Decimal(0),
                emi_schedule=emi_schedule,
                optimal_tenure_months=optimal_tenure,
                tenure_options=tenure_options,
                risk_category=risk_category,
                risk_score=round(risk_score, 2),
                foir_ratio=foir,
                dti_ratio=dti,
                ltv_ratio=ltv_ratio,
                processing_fee=processing_fee,
                total_cost=total_cost,
                approval_factors=approval_factors,
                rejection_factors=rejection_reasons,
                reason_codes=reason_codes,
                recommendations=recommendations,
                rule_based_score=round(rule_based_score, 2),
                ml_model_score=round(ml_approval_prob, 2),
                hybrid_score=round(hybrid_score, 2)
            )
            
        except Exception as e:
            logger.error(f"Lender evaluation error for {lender.lender_name}: {str(e)}")
            # Return rejected result on error
            return self._create_error_lender_result(lender)
    
    def _calculate_emi(
        self, 
        principal: Decimal, 
        interest_rate: float, 
        tenure_months: int
    ) -> Decimal:
        """Calculate EMI using standard formula"""
        if tenure_months == 0:
            return Decimal(0)
        
        monthly_rate = interest_rate / (12 * 100)
        
        if monthly_rate == 0:
            return principal / tenure_months
        
        emi = principal * Decimal(monthly_rate) * Decimal((1 + monthly_rate) ** tenure_months) / \
              Decimal((1 + monthly_rate) ** tenure_months - 1)
        
        return emi.quantize(Decimal('0.01'))
    
    def _calculate_rule_based_score(
        self,
        application: LoanApplicationRequest,
        lender: LenderProfile,
        cibil: int,
        foir: float,
        dti: float
    ) -> float:
        """Calculate rule-based eligibility score"""
        score = 50.0
        
        # Credit score (30%)
        if cibil >= 750:
            score += 30
        elif cibil >= 700:
            score += 20
        elif cibil >= 650:
            score += 10
        else:
            score -= 10
        
        # FOIR (25%)
        if foir <= 0.30:
            score += 25
        elif foir <= 0.40:
            score += 15
        elif foir <= 0.50:
            score += 5
        else:
            score -= 15
        
        # DTI (15%)
        if dti <= 2:
            score += 15
        elif dti <= 4:
            score += 8
        elif dti <= 6:
            score += 3
        
        # Employment (10%)
        if application.employment_info.employment_type.value == "Salaried":
            score += 5
            if application.employment_info.years_with_current_employer and \
               application.employment_info.years_with_current_employer >= 2:
                score += 5
        
        # Banking (10%)
        if application.banking_info.number_of_bounced_transactions == 0:
            score += 10
        else:
            score -= 10
        
        # Delinquency (10%)
        if application.credit_info.dpd_last_12_months == 0:
            score += 10
        elif application.credit_info.dpd_last_12_months <= 30:
            score += 5
        else:
            score -= 15
        
        return max(0, min(100, score))
    
    def _determine_risk_category(
        self, 
        creditworthiness: float, 
        fraud_score: float
    ) -> RiskCategory:
        """Determine overall risk category"""
        # Adjust creditworthiness for fraud risk
        adjusted_score = creditworthiness - (fraud_score * 0.5)
        
        if adjusted_score >= 80:
            return RiskCategory.VERY_LOW
        elif adjusted_score >= 65:
            return RiskCategory.LOW
        elif adjusted_score >= 50:
            return RiskCategory.MEDIUM
        elif adjusted_score >= 35:
            return RiskCategory.HIGH
        else:
            return RiskCategory.VERY_HIGH
    
    def _determine_lender_risk_category(
        self,
        cibil: int,
        foir: float,
        dti: float,
        hybrid_score: float
    ) -> RiskCategory:
        """Determine risk category for specific lender"""
        if hybrid_score >= 80 and cibil >= 750 and foir <= 0.35:
            return RiskCategory.VERY_LOW
        elif hybrid_score >= 65 and cibil >= 700 and foir <= 0.45:
            return RiskCategory.LOW
        elif hybrid_score >= 50 and cibil >= 650 and foir <= 0.55:
            return RiskCategory.MEDIUM
        elif hybrid_score >= 35:
            return RiskCategory.HIGH
        else:
            return RiskCategory.VERY_HIGH
    
    def _calculate_risk_score(
        self,
        cibil: int,
        foir: float,
        dti: float,
        dpd: int
    ) -> float:
        """Calculate numerical risk score (0-100, higher = more risk)"""
        risk = 50.0
        
        # Credit score component
        if cibil >= 750:
            risk -= 20
        elif cibil >= 700:
            risk -= 10
        elif cibil >= 650:
            risk += 0
        else:
            risk += 20
        
        # FOIR component
        risk += (foir - 0.40) * 50
        
        # DTI component
        risk += (dti - 3) * 5
        
        # Delinquency component
        risk += dpd * 0.5
        
        return max(0, min(100, risk))
    
    def _calculate_processing_fee(
        self, 
        loan_amount: Decimal, 
        lender: LenderProfile
    ) -> Decimal:
        """Calculate processing fee"""
        if loan_amount == 0:
            return Decimal(0)
        
        fee = loan_amount * Decimal(lender.processing_fee_percentage / 100)
        fee = max(lender.processing_fee_min, min(fee, lender.processing_fee_max))
        
        return fee.quantize(Decimal('0.01'))
    
    def _generate_emi_schedule(
        self,
        principal: Decimal,
        interest_rate: float,
        tenure_months: int,
        max_months: int = 12
    ) -> List[Dict]:
        """Generate EMI amortization schedule (first year)"""
        if principal == 0 or tenure_months == 0:
            return []
        
        monthly_rate = interest_rate / (12 * 100)
        emi = self._calculate_emi(principal, interest_rate, tenure_months)
        
        schedule = []
        balance = principal
        
        for month in range(1, min(tenure_months + 1, max_months + 1)):
            interest = balance * Decimal(monthly_rate)
            principal_paid = emi - interest
            balance -= principal_paid
            
            schedule.append({
                "month": month,
                "emi": float(emi),
                "principal": float(principal_paid),
                "interest": float(interest),
                "balance": float(max(balance, 0))
            })
        
        return schedule
    
    def _determine_optimal_tenure(
        self,
        application: LoanApplicationRequest,
        lender: LenderProfile,
        interest_rate: float
    ) -> int:
        """Determine optimal tenure balancing EMI and total interest"""
        loan_amount = application.loan_amount_requested
        monthly_income = application.employment_info.monthly_net_income
        
        # Target EMI: 30-35% of monthly income
        target_emi = monthly_income * Decimal("0.32")
        
        # Binary search for optimal tenure
        min_tenure = lender.min_tenure_months
        max_tenure = min(lender.max_tenure_months, application.loan_tenure_months)
        
        best_tenure = application.loan_tenure_months
        
        for tenure in range(min_tenure, max_tenure + 1, 6):
            emi = self._calculate_emi(loan_amount, interest_rate, tenure)
            if emi <= target_emi:
                best_tenure = tenure
                break
        
        return best_tenure
    
    def _generate_tenure_options(
        self,
        loan_type: LoanType,
        lender: LenderProfile
    ) -> List[int]:
        """Generate tenure options"""
        min_t = lender.min_tenure_months
        max_t = lender.max_tenure_months
        
        if loan_type == LoanType.PERSONAL:
            options = [12, 24, 36, 48, 60, 84]
        elif loan_type == LoanType.HOME:
            options = [60, 120, 180, 240, 300, 360]
        elif loan_type == LoanType.VEHICLE:
            options = [12, 24, 36, 48, 60, 84]
        elif loan_type == LoanType.EDUCATION:
            options = [36, 60, 84, 120, 180]
        else:
            options = [12, 24, 36, 48, 60, 84, 120]
        
        # Filter by lender limits
        return [t for t in options if min_t <= t <= max_t]
    
    def _generate_approval_factors(
        self,
        application: LoanApplicationRequest,
        cibil: int,
        foir: float,
        dti: float,
        is_eligible: bool
    ) -> Tuple[List[str], List[str]]:
        """Generate approval/rejection factors and reason codes"""
        factors = []
        codes = []
        
        if cibil >= 750:
            factors.append(f"Excellent credit score: {cibil}")
            codes.append("CREDIT_EXCELLENT")
        elif cibil >= 700:
            factors.append(f"Good credit score: {cibil}")
            codes.append("CREDIT_GOOD")
        
        if foir <= 0.35:
            factors.append(f"Low debt burden (FOIR: {foir:.1%})")
            codes.append("FOIR_LOW")
        
        if application.credit_info.dpd_last_12_months == 0:
            factors.append("Clean repayment history")
            codes.append("REPAYMENT_CLEAN")
        
        if application.employment_info.employment_type.value == "Salaried":
            factors.append("Stable salaried employment")
            codes.append("EMPLOYMENT_SALARIED")
        
        return factors, codes
    
    def _generate_recommendations(
        self,
        application: LoanApplicationRequest,
        lender: LenderProfile,
        is_eligible: bool,
        max_eligible: Decimal,
        requested: Decimal
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if not is_eligible:
            if max_eligible > 0 and max_eligible < requested:
                recommendations.append(f"Consider applying for ₹{max_eligible:,.0f} instead of ₹{requested:,.0f}")
            
            cibil = application.credit_info.cibil_score or 0
            if cibil < 700:
                recommendations.append("Improve credit score by timely payments")
            
            if application.credit_info.credit_card_utilization_ratio > 50:
                recommendations.append("Reduce credit card utilization below 30%")
        
        return recommendations
    
    def _calculate_applicant_creditworthiness(
        self,
        application: LoanApplicationRequest,
        cibil: int
    ) -> float:
        """Calculate overall applicant creditworthiness score"""
        score = 0.0
        
        # Credit score (40%)
        if cibil >= 750:
            score += 40
        elif cibil >= 700:
            score += 30
        elif cibil >= 650:
            score += 20
        elif cibil > 0:
            score += 10
        
        # Income (20%)
        income = float(application.employment_info.monthly_net_income)
        if income >= 100000:
            score += 20
        elif income >= 50000:
            score += 15
        elif income >= 25000:
            score += 10
        else:
            score += 5
        
        # Employment (15%)
        if application.employment_info.employment_type.value == "Salaried":
            score += 8
        years_exp = application.employment_info.years_with_current_employer or 0
        if years_exp >= 3:
            score += 7
        elif years_exp >= 1:
            score += 4
        
        # Credit behavior (15%)
        if application.credit_info.dpd_last_12_months == 0:
            score += 15
        elif application.credit_info.dpd_last_12_months <= 30:
            score += 8
        
        # Banking (10%)
        if application.banking_info.number_of_bounced_transactions == 0:
            score += 10
        
        return min(100, score)
    
    def _generate_comprehensive_prediction(
        self,
        application_id: str,
        application: LoanApplicationRequest,
        all_lender_results: List[LoanEligibilityResult],
        eligible_lenders: List[LoanEligibilityResult],
        applicant_risk: RiskCategory,
        applicant_creditworthiness: float,
        fraud_result: any
    ) -> ComprehensiveLoanPrediction:
        """Generate comprehensive prediction response"""
        
        overall_eligible = len(eligible_lenders) > 0
        
        # Best lender
        best_lender = eligible_lenders[0] if eligible_lenders else None
        
        # Top 3 lenders
        top_3 = eligible_lenders[:3] if len(eligible_lenders) >= 3 else eligible_lenders
        
        # Aggregate statistics
        if eligible_lenders:
            avg_interest = sum(l.estimated_interest_rate for l in eligible_lenders) / len(eligible_lenders)
            median_sanction = sorted([l.recommended_sanction_amount for l in eligible_lenders])[len(eligible_lenders) // 2]
            best_interest = min(l.estimated_interest_rate for l in eligible_lenders)
            highest_sanction = max(l.recommended_sanction_amount for l in eligible_lenders)
        else:
            avg_interest = 0.0
            median_sanction = Decimal(0)
            best_interest = 0.0
            highest_sanction = Decimal(0)
        
        # Credit score improvement tips
        improvement_tips = self._generate_credit_improvement_tips(application)
        
        # Eligibility improvement suggestions
        eligibility_suggestions = self._generate_eligibility_suggestions(
            application, all_lender_results
        )
        
        # Document requirements
        doc_requirements = self._generate_document_requirements(application)
        
        # Future eligibility forecast
        future_6m = self._forecast_future_eligibility(application, 6)
        future_12m = self._forecast_future_eligibility(application, 12)
        
        return ComprehensiveLoanPrediction(
            application_id=application_id,
            overall_eligible=overall_eligible,
            total_eligible_lenders=len(eligible_lenders),
            lender_results=all_lender_results,
            best_lender=best_lender,
            top_3_lenders=top_3,
            applicant_risk_category=applicant_risk,
            applicant_creditworthiness_score=round(applicant_creditworthiness, 2),
            average_interest_rate=round(avg_interest, 2),
            median_sanction_amount=median_sanction,
            best_interest_rate=round(best_interest, 2),
            highest_sanction_amount=highest_sanction,
            credit_score_improvement_tips=improvement_tips,
            eligibility_improvement_suggestions=eligibility_suggestions,
            document_requirements=doc_requirements,
            future_eligibility_6_months=future_6m,
            future_eligibility_12_months=future_12m,
            fraud_risk_flag=fraud_result.fraud_risk_score > 50,
            anomaly_detected=fraud_result.anomaly_score > 30
        )
    
    def _generate_credit_improvement_tips(
        self,
        application: LoanApplicationRequest
    ) -> List[str]:
        """Generate credit score improvement tips"""
        tips = []
        
        cibil = application.credit_info.cibil_score or 0
        
        if cibil < 750:
            tips.append("Pay all EMIs and credit card bills on time for next 6 months")
        
        if application.credit_info.credit_card_utilization_ratio > 30:
            tips.append("Reduce credit card utilization below 30%")
        
        if application.credit_info.number_of_enquiries_last_3_months > 3:
            tips.append("Avoid multiple loan enquiries - wait 3-6 months before next application")
        
        if application.credit_info.credit_history_length_months < 24:
            tips.append("Build longer credit history - maintain active credit accounts")
        
        if application.credit_info.dpd_last_12_months > 0:
            tips.append("Maintain clean repayment record for 12-24 months")
        
        return tips
    
    def _generate_eligibility_suggestions(
        self,
        application: LoanApplicationRequest,
        lender_results: List[LoanEligibilityResult]
    ) -> List[str]:
        """Generate eligibility improvement suggestions"""
        suggestions = []
        
        # Analyze rejection reasons across lenders
        all_rejections = []
        for result in lender_results:
            all_rejections.extend(result.rejection_factors)
        
        if any("Income" in r for r in all_rejections):
            suggestions.append("Increase monthly income or include co-applicant income")
        
        if any("FOIR" in r or "debt burden" in r for r in all_rejections):
            suggestions.append("Reduce existing loan obligations before applying")
        
        if any("Credit score" in r for r in all_rejections):
            suggestions.append("Work on improving credit score before reapplying")
        
        if any("Age" in r for r in all_rejections):
            suggestions.append("Consider shorter loan tenure")
        
        return suggestions
    
    def _generate_document_requirements(
        self,
        application: LoanApplicationRequest
    ) -> List[str]:
        """Generate document requirements"""
        docs = [
            "PAN Card",
            "Aadhaar Card",
            "Last 6 months bank statements",
            "Address proof (utility bill/rental agreement)"
        ]
        
        if application.employment_info.employment_type.value == "Salaried":
            docs.extend([
                "Last 3 months salary slips",
                "Employment letter/offer letter"
            ])
        else:
            docs.extend([
                "Last 2 years ITR with computation",
                "Business registration documents",
                "GST returns (if applicable)"
            ])
        
        if application.loan_type == LoanType.HOME:
            docs.extend([
                "Property documents",
                "Approved building plan",
                "Sale agreement"
            ])
        
        return docs
    
    def _forecast_future_eligibility(
        self,
        application: LoanApplicationRequest,
        months: int
    ) -> Dict[str, any]:
        """Forecast future eligibility improvement"""
        
        current_cibil = application.credit_info.cibil_score or 650
        
        # Assume credit score improvement with good behavior
        projected_cibil = min(900, current_cibil + (months * 3))
        
        # Assume some loan paydown
        current_emi = float(application.credit_info.total_emi_obligations)
        projected_emi = max(0, current_emi - (months * 1000))
        
        return {
            "projected_credit_score": projected_cibil,
            "projected_monthly_emi": projected_emi,
            "estimated_eligibility_improvement": f"{min(20, months * 2)}%",
            "recommendation": f"With consistent payments, eligibility could improve in {months} months"
        }
    
    def _generate_application_id(self) -> str:
        """Generate unique application ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"LOAN{timestamp}"
    
    def _create_kyc_failed_response(
        self, 
        application_id: str, 
        kyc_report: Dict
    ) -> ComprehensiveLoanPrediction:
        """Create response for KYC failure"""
        return ComprehensiveLoanPrediction(
            application_id=application_id,
            overall_eligible=False,
            total_eligible_lenders=0,
            lender_results=[],
            applicant_risk_category=RiskCategory.VERY_HIGH,
            applicant_creditworthiness_score=0.0,
            average_interest_rate=0.0,
            median_sanction_amount=Decimal(0),
            best_interest_rate=0.0,
            highest_sanction_amount=Decimal(0),
            eligibility_improvement_suggestions=[
                "Complete KYC verification",
                "Ensure all documents are valid and verified"
            ]
        )
    
    def _create_fraud_rejected_response(
        self,
        application_id: str,
        fraud_result: any
    ) -> ComprehensiveLoanPrediction:
        """Create response for fraud rejection"""
        return ComprehensiveLoanPrediction(
            application_id=application_id,
            overall_eligible=False,
            total_eligible_lenders=0,
            lender_results=[],
            applicant_risk_category=RiskCategory.VERY_HIGH,
            applicant_creditworthiness_score=0.0,
            average_interest_rate=0.0,
            median_sanction_amount=Decimal(0),
            best_interest_rate=0.0,
            highest_sanction_amount=Decimal(0),
            fraud_risk_flag=True,
            eligibility_improvement_suggestions=[
                "Application flagged for review",
                "Contact support for clarification"
            ]
        )
    
    def _create_no_lenders_response(
        self,
        application_id: str
    ) -> ComprehensiveLoanPrediction:
        """Create response when no lenders support loan type"""
        return ComprehensiveLoanPrediction(
            application_id=application_id,
            overall_eligible=False,
            total_eligible_lenders=0,
            lender_results=[],
            applicant_risk_category=RiskCategory.MEDIUM,
            applicant_creditworthiness_score=50.0,
            average_interest_rate=0.0,
            median_sanction_amount=Decimal(0),
            best_interest_rate=0.0,
            highest_sanction_amount=Decimal(0),
            eligibility_improvement_suggestions=[
                "No lenders currently support this loan type"
            ]
        )
    
    def _create_error_response(self, error_msg: str) -> ComprehensiveLoanPrediction:
        """Create error response"""
        return ComprehensiveLoanPrediction(
            application_id="ERROR",
            overall_eligible=False,
            total_eligible_lenders=0,
            lender_results=[],
            applicant_risk_category=RiskCategory.HIGH,
            applicant_creditworthiness_score=0.0,
            average_interest_rate=0.0,
            median_sanction_amount=Decimal(0),
            best_interest_rate=0.0,
            highest_sanction_amount=Decimal(0),
            eligibility_improvement_suggestions=[
                f"System error: {error_msg}"
            ]
        )
    
    def _create_error_lender_result(self, lender: LenderProfile) -> LoanEligibilityResult:
        """Create error result for lender"""
        return LoanEligibilityResult(
            lender_id=lender.lender_id,
            lender_name=lender.lender_name,
            lender_type=lender.lender_type,
            is_eligible=False,
            approval_probability=0.0,
            confidence_score=0.0,
            max_eligible_amount=Decimal(0),
            recommended_sanction_amount=Decimal(0),
            sanctioned_amount_range={"min": Decimal(0), "max": Decimal(0)},
            estimated_interest_rate=0.0,
            interest_rate_range={"min": 0.0, "max": 0.0},
            emi_amount=Decimal(0),
            optimal_tenure_months=0,
            risk_category=RiskCategory.HIGH,
            risk_score=100.0,
            foir_ratio=0.0,
            dti_ratio=0.0,
            processing_fee=Decimal(0),
            total_cost=Decimal(0),
            rejection_factors=["System error during evaluation"],
            rule_based_score=0.0,
            ml_model_score=0.0,
            hybrid_score=0.0
        )


# Singleton instance
eligibility_engine = LoanEligibilityEngine()
