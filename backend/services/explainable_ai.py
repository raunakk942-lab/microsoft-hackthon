"""
Explainable AI Engine for Loan Decisions
Provides human-readable explanations for approval/rejection decisions
with reason codes and improvement suggestions
"""

import logging
from typing import List, Dict, Tuple, Optional
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class ReasonCode(str, Enum):
    """Standard reason codes for loan decisions"""
    # Positive Reasons
    EXCELLENT_CREDIT = "EXCELLENT_CREDIT"
    HIGH_INCOME = "HIGH_INCOME"
    LOW_DEBT_BURDEN = "LOW_DEBT_BURDEN"
    STABLE_EMPLOYMENT = "STABLE_EMPLOYMENT"
    STRONG_ASSETS = "STRONG_ASSETS"
    CLEAN_REPAYMENT = "CLEAN_REPAYMENT"
    
    # Negative Reasons
    LOW_CREDIT_SCORE = "LOW_CREDIT_SCORE"
    HIGH_DTI = "HIGH_DTI"
    INSUFFICIENT_INCOME = "INSUFFICIENT_INCOME"
    SHORT_EMPLOYMENT = "SHORT_EMPLOYMENT"
    HIGH_EXISTING_LOANS = "HIGH_EXISTING_LOANS"
    RECENT_DEFAULTS = "RECENT_DEFAULTS"
    RECENT_INQUIRIES = "RECENT_INQUIRIES"
    AGE_CRITERIA = "AGE_CRITERIA"
    INCOMPLETE_KYC = "INCOMPLETE_KYC"
    FRAUD_RISK = "FRAUD_RISK"
    
    # Neutral Reasons
    MODERATE_SCORE = "MODERATE_SCORE"
    AVERAGE_INCOME = "AVERAGE_INCOME"


@dataclass
class ExplanationPoint:
    """Single explanation point with reason code"""
    reason_code: ReasonCode
    impact: str  # "positive", "negative", "neutral"
    weight: float  # 0-100 importance
    message: str
    improvement_tip: Optional[str] = None


@dataclass
class LoanDecisionExplanation:
    """Complete explanation for loan decision"""
    decision: str  # "approved", "rejected", "conditional"
    primary_reasons: List[ExplanationPoint]
    secondary_reasons: List[ExplanationPoint]
    overall_summary: str
    improvement_suggestions: List[str]
    confidence_score: float
    risk_factors: List[str]
    positive_factors: List[str]


class ExplainableAIEngine:
    """Engine to generate human-readable explanations for loan decisions"""
    
    def __init__(self):
        self.reason_templates = self._initialize_reason_templates()
        self.improvement_tips = self._initialize_improvement_tips()
    
    def _initialize_reason_templates(self) -> Dict[ReasonCode, str]:
        """Initialize human-readable message templates"""
        return {
            # Positive
            ReasonCode.EXCELLENT_CREDIT: "Your credit score of {score} is excellent and shows responsible credit behavior.",
            ReasonCode.HIGH_INCOME: "Your monthly income of ₹{income} meets and exceeds the lender's requirements.",
            ReasonCode.LOW_DEBT_BURDEN: "Your debt-to-income ratio of {dti}% is healthy, indicating good financial management.",
            ReasonCode.STABLE_EMPLOYMENT: "Your {years} years of stable employment demonstrates income stability.",
            ReasonCode.STRONG_ASSETS: "Your assets worth ₹{assets} provide additional security and financial strength.",
            ReasonCode.CLEAN_REPAYMENT: "Your perfect repayment history with no defaults builds strong credibility.",
            
            # Negative
            ReasonCode.LOW_CREDIT_SCORE: "Your credit score of {score} is below the minimum requirement of {min_score}.",
            ReasonCode.HIGH_DTI: "Your debt-to-income ratio of {dti}% exceeds the maximum allowed {max_dti}%.",
            ReasonCode.INSUFFICIENT_INCOME: "Your monthly income of ₹{income} is below the minimum ₹{min_income} required.",
            ReasonCode.SHORT_EMPLOYMENT: "Your employment tenure of {months} months is below the minimum {min_months} months.",
            ReasonCode.HIGH_EXISTING_LOANS: "You have {count} existing loans totaling ₹{amount}, indicating high credit utilization.",
            ReasonCode.RECENT_DEFAULTS: "You have {count} payment defaults in the last {months} months.",
            ReasonCode.RECENT_INQUIRIES: "You have {count} credit inquiries in the last {months} months, suggesting credit hunger.",
            ReasonCode.AGE_CRITERIA: "Age of {age} years doesn't meet the lender's age criteria ({min_age}-{max_age} years).",
            ReasonCode.INCOMPLETE_KYC: "KYC verification incomplete: {missing_docs}.",
            ReasonCode.FRAUD_RISK: "Our fraud detection system flagged potential risk indicators.",
            
            # Neutral
            ReasonCode.MODERATE_SCORE: "Your credit score of {score} is moderate and may limit lender options.",
            ReasonCode.AVERAGE_INCOME: "Your income of ₹{income} meets basic requirements but limits loan amount.",
        }
    
    def _initialize_improvement_tips(self) -> Dict[ReasonCode, str]:
        """Initialize improvement suggestions"""
        return {
            ReasonCode.LOW_CREDIT_SCORE: "Improve your credit score by: (1) Paying all EMIs on time, (2) Reducing credit card utilization below 30%, (3) Not closing old credit accounts, (4) Disputing any errors in credit report.",
            ReasonCode.HIGH_DTI: "Reduce your debt-to-income ratio by: (1) Increasing your income through additional sources, (2) Paying off smaller loans first, (3) Consolidating high-interest debts, (4) Avoiding new credit.",
            ReasonCode.INSUFFICIENT_INCOME: "Increase your chances by: (1) Adding a co-applicant with stable income, (2) Including all income sources (rental, freelance, investments), (3) Waiting for a salary increment.",
            ReasonCode.SHORT_EMPLOYMENT: "Build employment stability by: (1) Staying in current job for at least 2 years, (2) Providing proof of consistent income from previous jobs, (3) Showing salary growth trajectory.",
            ReasonCode.HIGH_EXISTING_LOANS: "Manage existing loans by: (1) Closing smaller loans first, (2) Consolidating loans at lower interest, (3) Prepaying high-interest debts, (4) Improving on-time payment record.",
            ReasonCode.RECENT_DEFAULTS: "Rebuild credit by: (1) Clearing all outstanding defaults immediately, (2) Setting up auto-pay for all EMIs, (3) Maintaining 6 months of perfect payment history, (4) Writing explanations for past defaults.",
            ReasonCode.RECENT_INQUIRIES: "Avoid too many applications by: (1) Researching lender criteria before applying, (2) Using eligibility checkers instead of formal applications, (3) Waiting 3-6 months between applications.",
            ReasonCode.AGE_CRITERIA: "Consider: (1) Applying to lenders with wider age criteria, (2) Adding a co-applicant who meets age requirements, (3) For senior citizens: looking at reverse mortgages or senior-specific products.",
            ReasonCode.INCOMPLETE_KYC: "Complete KYC by: (1) Submitting all required documents, (2) Ensuring documents are clear and valid, (3) Verifying PAN and Aadhaar are linked, (4) Updating address proofs.",
            ReasonCode.FRAUD_RISK: "Clear fraud flags by: (1) Ensuring all information is accurate and verifiable, (2) Providing supporting documents, (3) Explaining any discrepancies, (4) Contacting support for manual review.",
        }
    
    def explain_loan_decision(
        self,
        eligibility_result: Dict,
        application_data: Dict,
        lender_specific: bool = False
    ) -> LoanDecisionExplanation:
        """
        Generate comprehensive explanation for loan decision
        
        Args:
            eligibility_result: Result from eligibility engine
            application_data: Original application data
            lender_specific: Whether this is for a specific lender
            
        Returns:
            LoanDecisionExplanation with detailed reasoning
        """
        primary_reasons = []
        secondary_reasons = []
        risk_factors = []
        positive_factors = []
        
        # Extract key metrics
        credit_score = application_data.get('credit_score', 0)
        monthly_income = application_data.get('monthly_income', 0)
        dti_ratio = application_data.get('dti_ratio', 0)
        employment_months = application_data.get('employment_months', 0)
        
        # Analyze credit score
        if credit_score >= 750:
            primary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.EXCELLENT_CREDIT,
                impact="positive",
                weight=95,
                message=self.reason_templates[ReasonCode.EXCELLENT_CREDIT].format(score=credit_score)
            ))
            positive_factors.append(f"Excellent credit score: {credit_score}")
        elif credit_score >= 650:
            secondary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.MODERATE_SCORE,
                impact="neutral",
                weight=60,
                message=self.reason_templates[ReasonCode.MODERATE_SCORE].format(score=credit_score)
            ))
        else:
            primary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.LOW_CREDIT_SCORE,
                impact="negative",
                weight=90,
                message=self.reason_templates[ReasonCode.LOW_CREDIT_SCORE].format(
                    score=credit_score, min_score=650
                ),
                improvement_tip=self.improvement_tips[ReasonCode.LOW_CREDIT_SCORE]
            ))
            risk_factors.append(f"Credit score below threshold: {credit_score}")
        
        # Analyze income
        if monthly_income >= 50000:
            primary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.HIGH_INCOME,
                impact="positive",
                weight=85,
                message=self.reason_templates[ReasonCode.HIGH_INCOME].format(
                    income=f"{monthly_income:,.0f}"
                )
            ))
            positive_factors.append(f"Strong income: ₹{monthly_income:,.0f}")
        elif monthly_income >= 25000:
            secondary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.AVERAGE_INCOME,
                impact="neutral",
                weight=50,
                message=self.reason_templates[ReasonCode.AVERAGE_INCOME].format(
                    income=f"{monthly_income:,.0f}"
                )
            ))
        
        # Analyze DTI
        if dti_ratio <= 40:
            primary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.LOW_DEBT_BURDEN,
                impact="positive",
                weight=80,
                message=self.reason_templates[ReasonCode.LOW_DEBT_BURDEN].format(
                    dti=f"{dti_ratio:.1f}"
                )
            ))
            positive_factors.append(f"Healthy DTI ratio: {dti_ratio:.1f}%")
        elif dti_ratio > 50:
            primary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.HIGH_DTI,
                impact="negative",
                weight=85,
                message=self.reason_templates[ReasonCode.HIGH_DTI].format(
                    dti=f"{dti_ratio:.1f}", max_dti=50
                ),
                improvement_tip=self.improvement_tips[ReasonCode.HIGH_DTI]
            ))
            risk_factors.append(f"High DTI ratio: {dti_ratio:.1f}%")
        
        # Analyze employment stability
        if employment_months >= 24:
            secondary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.STABLE_EMPLOYMENT,
                impact="positive",
                weight=70,
                message=self.reason_templates[ReasonCode.STABLE_EMPLOYMENT].format(
                    years=f"{employment_months/12:.1f}"
                )
            ))
            positive_factors.append(f"Stable employment: {employment_months} months")
        elif employment_months < 12:
            secondary_reasons.append(ExplanationPoint(
                reason_code=ReasonCode.SHORT_EMPLOYMENT,
                impact="negative",
                weight=65,
                message=self.reason_templates[ReasonCode.SHORT_EMPLOYMENT].format(
                    months=employment_months, min_months=12
                ),
                improvement_tip=self.improvement_tips[ReasonCode.SHORT_EMPLOYMENT]
            ))
            risk_factors.append(f"Short employment tenure: {employment_months} months")
        
        # Determine overall decision
        is_approved = eligibility_result.get('is_approved', False)
        approval_probability = eligibility_result.get('approval_probability', 0)
        
        if is_approved:
            decision = "approved"
            overall_summary = self._generate_approval_summary(
                primary_reasons, approval_probability, positive_factors
            )
        elif approval_probability >= 40:
            decision = "conditional"
            overall_summary = self._generate_conditional_summary(
                primary_reasons, secondary_reasons, approval_probability
            )
        else:
            decision = "rejected"
            overall_summary = self._generate_rejection_summary(
                primary_reasons, risk_factors
            )
        
        # Generate improvement suggestions
        improvement_suggestions = [
            reason.improvement_tip 
            for reason in primary_reasons + secondary_reasons 
            if reason.improvement_tip
        ]
        
        return LoanDecisionExplanation(
            decision=decision,
            primary_reasons=sorted(primary_reasons, key=lambda x: x.weight, reverse=True),
            secondary_reasons=sorted(secondary_reasons, key=lambda x: x.weight, reverse=True),
            overall_summary=overall_summary,
            improvement_suggestions=improvement_suggestions,
            confidence_score=approval_probability,
            risk_factors=risk_factors,
            positive_factors=positive_factors
        )
    
    def _generate_approval_summary(
        self, 
        reasons: List[ExplanationPoint], 
        probability: float,
        positive_factors: List[str]
    ) -> str:
        """Generate summary for approved applications"""
        top_reasons = [r.message for r in reasons[:2] if r.impact == "positive"]
        summary = f"✅ **Congratulations!** Your loan application has been approved with {probability:.0f}% confidence. "
        
        if top_reasons:
            summary += f"Key strengths: {' '.join(top_reasons[:2])} "
        
        summary += "You're eligible for competitive interest rates and flexible terms from multiple lenders."
        return summary
    
    def _generate_conditional_summary(
        self,
        primary: List[ExplanationPoint],
        secondary: List[ExplanationPoint],
        probability: float
    ) -> str:
        """Generate summary for conditional approvals"""
        summary = f"⚠️ **Conditional Approval** ({probability:.0f}% probability). Your application shows potential but needs strengthening. "
        
        negative_reasons = [r for r in primary + secondary if r.impact == "negative"]
        if negative_reasons:
            summary += f"Main concern: {negative_reasons[0].message} "
        
        summary += "Consider applying with a co-applicant or after addressing the highlighted areas."
        return summary
    
    def _generate_rejection_summary(
        self,
        reasons: List[ExplanationPoint],
        risk_factors: List[str]
    ) -> str:
        """Generate summary for rejected applications"""
        summary = "❌ **Application Not Approved**. We're unable to approve your application at this time. "
        
        negative_reasons = [r for r in reasons if r.impact == "negative"]
        if negative_reasons:
            summary += f"Primary reason: {negative_reasons[0].message} "
        
        summary += "Please review the improvement suggestions below and reapply after 3-6 months."
        return summary
    
    def generate_comparison_explanation(
        self,
        lender_results: List[Dict]
    ) -> Dict[str, str]:
        """
        Generate comparative explanations across lenders
        
        Args:
            lender_results: List of lender-specific results
            
        Returns:
            Dictionary of lender comparisons
        """
        comparisons = {}
        
        # Sort by approval probability
        sorted_lenders = sorted(
            lender_results, 
            key=lambda x: x.get('approval_probability', 0), 
            reverse=True
        )
        
        if not sorted_lenders:
            return {}
        
        # Best lender
        best = sorted_lenders[0]
        comparisons['best_lender'] = (
            f"**{best['lender_name']}** offers your best chance with "
            f"{best['approval_probability']:.0f}% approval probability, "
            f"interest rate of {best.get('interest_rate_min', 0):.2f}%-{best.get('interest_rate_max', 0):.2f}%, "
            f"and maximum loan amount of ₹{best.get('max_sanction_amount', 0):,.0f}."
        )
        
        # Why variations exist
        if len(sorted_lenders) > 1:
            diff = sorted_lenders[0]['approval_probability'] - sorted_lenders[-1]['approval_probability']
            comparisons['variation_reason'] = (
                f"Different lenders show varying approval chances (up to {diff:.0f}% difference) "
                f"because they have different risk appetites, credit score requirements, "
                f"income criteria, and target customer segments."
            )
        
        return comparisons
    
    def explain_interest_rate(
        self,
        rate: float,
        credit_score: int,
        loan_amount: float,
        tenure_months: int
    ) -> str:
        """Generate explanation for interest rate offered"""
        
        base_rate = 10.5
        explanation = f"Your interest rate of {rate:.2f}% is calculated based on: "
        
        factors = []
        
        # Credit score impact
        if credit_score >= 750:
            factors.append(f"**Excellent credit score** ({credit_score}): -1.5% discount")
        elif credit_score >= 700:
            factors.append(f"**Good credit score** ({credit_score}): -0.5% discount")
        elif credit_score < 650:
            factors.append(f"**Lower credit score** ({credit_score}): +2.0% premium")
        
        # Loan amount impact
        if loan_amount >= 1000000:
            factors.append(f"**High loan amount** (₹{loan_amount:,.0f}): +0.5% for risk")
        
        # Tenure impact
        if tenure_months > 60:
            factors.append(f"**Long tenure** ({tenure_months} months): +0.5% for extended risk")
        
        if factors:
            explanation += " | ".join(factors)
        else:
            explanation += "Base rate factors"
        
        return explanation


# Global instance
explainable_ai_engine = ExplainableAIEngine()
