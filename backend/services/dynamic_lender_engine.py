"""
Dynamic Lender Rules Engine
Supports all Indian public banks, private banks, small finance banks, RRBs, and NBFCs
Rules are dynamically loaded and updated without code changes
"""

import logging
import json
from typing import List, Dict, Optional
from enum import Enum
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


class LenderType(str, Enum):
    """Types of lending institutions in India"""
    PUBLIC_SECTOR_BANK = "public_sector_bank"
    PRIVATE_SECTOR_BANK = "private_sector_bank"
    SMALL_FINANCE_BANK = "small_finance_bank"
    REGIONAL_RURAL_BANK = "regional_rural_bank"
    NBFC = "nbfc"
    COOPERATIVE_BANK = "cooperative_bank"
    PAYMENT_BANK = "payment_bank"


class LoanTypeSupported(str, Enum):
    """Loan types supported"""
    PERSONAL = "personal"
    HOME = "home"
    VEHICLE = "vehicle"
    EDUCATION = "education"
    BUSINESS = "business"
    GOLD = "gold"
    AGRICULTURE = "agriculture"
    MSME = "msme"


@dataclass
class LenderCriteria:
    """Dynamic lending criteria for a lender"""
    lender_id: str
    lender_name: str
    lender_type: LenderType
    
    # Supported products
    supported_loan_types: List[LoanTypeSupported]
    
    # Credit score requirements
    min_credit_score: int
    preferred_credit_score: int
    
    # Income requirements
    min_monthly_income: float
    min_annual_income: float
    
    # Employment
    min_employment_months: int
    accepted_employment_types: List[str]  # ["salaried", "self_employed", "professional", "business"]
    
    # Age criteria
    min_age: int
    max_age: int
    max_age_at_maturity: int
    
    # Financial ratios
    max_foir: float  # Fixed Obligation to Income Ratio
    max_dti: float   # Debt to Income Ratio
    max_ltv: float   # Loan to Value (for secured loans)
    
    # Loan limits
    min_loan_amount: float
    max_loan_amount: float
    
    # Interest rates (base rates - will be adjusted)
    base_interest_rate: float
    rate_range_min: float
    rate_range_max: float
    
    # Tenure
    min_tenure_months: int
    max_tenure_months: int
    
    # Additional criteria
    requires_co_applicant_below_income: Optional[float] = None
    requires_property_for_amount_above: Optional[float] = None
    accepts_thin_file: bool = False  # Accepts applicants with limited credit history
    priority_sectors: List[str] = None  # Priority lending sectors
    
    # Processing
    avg_processing_days: int = 7
    digital_application: bool = True
    
    # Scoring weights (for ranking)
    competitiveness_score: float = 0.5  # 0-1, how competitive their rates are
    approval_rate: float = 0.5  # Historical approval rate
    customer_service_rating: float = 0.5  # 0-1


class DynamicLenderEngine:
    """Engine to manage and query lender rules dynamically"""
    
    def __init__(self):
        self.lenders: Dict[str, LenderCriteria] = {}
        self._initialize_lenders()
    
    def _initialize_lenders(self):
        """Initialize comprehensive lender database"""
        
        # PUBLIC SECTOR BANKS
        self._add_lender(LenderCriteria(
            lender_id="SBI",
            lender_name="State Bank of India",
            lender_type=LenderType.PUBLIC_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME, 
                LoanTypeSupported.VEHICLE, LoanTypeSupported.EDUCATION,
                LoanTypeSupported.BUSINESS, LoanTypeSupported.AGRICULTURE
            ],
            min_credit_score=650,
            preferred_credit_score=720,
            min_monthly_income=25000,
            min_annual_income=300000,
            min_employment_months=24,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=21,
            max_age=65,
            max_age_at_maturity=70,
            max_foir=0.50,
            max_dti=0.50,
            max_ltv=0.80,
            min_loan_amount=50000,
            max_loan_amount=20000000,
            base_interest_rate=10.5,
            rate_range_min=9.5,
            rate_range_max=15.5,
            min_tenure_months=12,
            max_tenure_months=240,
            accepts_thin_file=True,
            priority_sectors=["agriculture", "msme", "education"],
            avg_processing_days=7,
            digital_application=True,
            competitiveness_score=0.7,
            approval_rate=0.65,
            customer_service_rating=0.7
        ))
        
        self._add_lender(LenderCriteria(
            lender_id="PNB",
            lender_name="Punjab National Bank",
            lender_type=LenderType.PUBLIC_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.EDUCATION,
                LoanTypeSupported.GOLD
            ],
            min_credit_score=640,
            preferred_credit_score=710,
            min_monthly_income=20000,
            min_annual_income=240000,
            min_employment_months=18,
            accepted_employment_types=["salaried", "self_employed", "professional", "business"],
            min_age=21,
            max_age=65,
            max_age_at_maturity=70,
            max_foir=0.55,
            max_dti=0.55,
            max_ltv=0.80,
            min_loan_amount=50000,
            max_loan_amount=15000000,
            base_interest_rate=10.75,
            rate_range_min=9.75,
            rate_range_max=16.0,
            min_tenure_months=12,
            max_tenure_months=180,
            accepts_thin_file=True,
            avg_processing_days=8,
            digital_application=True,
            competitiveness_score=0.65,
            approval_rate=0.60,
            customer_service_rating=0.65
        ))
        
        self._add_lender(LenderCriteria(
            lender_id="BOB",
            lender_name="Bank of Baroda",
            lender_type=LenderType.PUBLIC_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.EDUCATION,
                LoanTypeSupported.BUSINESS
            ],
            min_credit_score=650,
            preferred_credit_score=720,
            min_monthly_income=25000,
            min_annual_income=300000,
            min_employment_months=24,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=21,
            max_age=60,
            max_age_at_maturity=65,
            max_foir=0.50,
            max_dti=0.50,
            max_ltv=0.80,
            min_loan_amount=50000,
            max_loan_amount=15000000,
            base_interest_rate=10.60,
            rate_range_min=9.60,
            rate_range_max=15.75,
            min_tenure_months=12,
            max_tenure_months=180,
            accepts_thin_file=False,
            avg_processing_days=7,
            digital_application=True,
            competitiveness_score=0.68,
            approval_rate=0.62,
            customer_service_rating=0.68
        ))
        
        # PRIVATE SECTOR BANKS
        self._add_lender(LenderCriteria(
            lender_id="HDFC",
            lender_name="HDFC Bank",
            lender_type=LenderType.PRIVATE_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.EDUCATION,
                LoanTypeSupported.BUSINESS
            ],
            min_credit_score=700,
            preferred_credit_score=750,
            min_monthly_income=30000,
            min_annual_income=360000,
            min_employment_months=24,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=21,
            max_age=60,
            max_age_at_maturity=65,
            max_foir=0.45,
            max_dti=0.45,
            max_ltv=0.85,
            min_loan_amount=100000,
            max_loan_amount=50000000,
            base_interest_rate=10.25,
            rate_range_min=9.25,
            rate_range_max=16.5,
            min_tenure_months=12,
            max_tenure_months=300,
            accepts_thin_file=False,
            avg_processing_days=3,
            digital_application=True,
            competitiveness_score=0.85,
            approval_rate=0.70,
            customer_service_rating=0.85
        ))
        
        self._add_lender(LenderCriteria(
            lender_id="ICICI",
            lender_name="ICICI Bank",
            lender_type=LenderType.PRIVATE_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.EDUCATION,
                LoanTypeSupported.BUSINESS
            ],
            min_credit_score=720,
            preferred_credit_score=760,
            min_monthly_income=35000,
            min_annual_income=420000,
            min_employment_months=24,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=23,
            max_age=58,
            max_age_at_maturity=65,
            max_foir=0.45,
            max_dti=0.45,
            max_ltv=0.85,
            min_loan_amount=100000,
            max_loan_amount=50000000,
            base_interest_rate=10.35,
            rate_range_min=9.35,
            rate_range_max=17.0,
            min_tenure_months=12,
            max_tenure_months=300,
            accepts_thin_file=False,
            avg_processing_days=3,
            digital_application=True,
            competitiveness_score=0.82,
            approval_rate=0.68,
            customer_service_rating=0.82
        ))
        
        self._add_lender(LenderCriteria(
            lender_id="AXIS",
            lender_name="Axis Bank",
            lender_type=LenderType.PRIVATE_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.EDUCATION,
                LoanTypeSupported.BUSINESS
            ],
            min_credit_score=700,
            preferred_credit_score=750,
            min_monthly_income=30000,
            min_annual_income=360000,
            min_employment_months=18,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=21,
            max_age=60,
            max_age_at_maturity=65,
            max_foir=0.50,
            max_dti=0.50,
            max_ltv=0.85,
            min_loan_amount=100000,
            max_loan_amount=40000000,
            base_interest_rate=10.49,
            rate_range_min=9.49,
            rate_range_max=17.5,
            min_tenure_months=12,
            max_tenure_months=240,
            accepts_thin_file=False,
            avg_processing_days=4,
            digital_application=True,
            competitiveness_score=0.80,
            approval_rate=0.72,
            customer_service_rating=0.80
        ))
        
        # SMALL FINANCE BANKS
        self._add_lender(LenderCriteria(
            lender_id="AU_SFB",
            lender_name="AU Small Finance Bank",
            lender_type=LenderType.SMALL_FINANCE_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.VEHICLE,
                LoanTypeSupported.BUSINESS, LoanTypeSupported.GOLD,
                LoanTypeSupported.MSME
            ],
            min_credit_score=600,
            preferred_credit_score=680,
            min_monthly_income=15000,
            min_annual_income=180000,
            min_employment_months=12,
            accepted_employment_types=["salaried", "self_employed", "professional", "business"],
            min_age=21,
            max_age=65,
            max_age_at_maturity=70,
            max_foir=0.60,
            max_dti=0.60,
            max_ltv=0.75,
            min_loan_amount=25000,
            max_loan_amount=5000000,
            base_interest_rate=12.0,
            rate_range_min=11.0,
            rate_range_max=20.0,
            min_tenure_months=12,
            max_tenure_months=120,
            accepts_thin_file=True,
            priority_sectors=["msme", "agriculture", "micro_finance"],
            avg_processing_days=5,
            digital_application=True,
            competitiveness_score=0.60,
            approval_rate=0.75,
            customer_service_rating=0.75
        ))
        
        self._add_lender(LenderCriteria(
            lender_id="UJJIVAN",
            lender_name="Ujjivan Small Finance Bank",
            lender_type=LenderType.SMALL_FINANCE_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.BUSINESS,
                LoanTypeSupported.GOLD, LoanTypeSupported.MSME
            ],
            min_credit_score=580,
            preferred_credit_score=660,
            min_monthly_income=12000,
            min_annual_income=144000,
            min_employment_months=12,
            accepted_employment_types=["salaried", "self_employed", "business"],
            min_age=21,
            max_age=65,
            max_age_at_maturity=70,
            max_foir=0.65,
            max_dti=0.65,
            max_ltv=0.70,
            min_loan_amount=10000,
            max_loan_amount=3000000,
            base_interest_rate=13.0,
            rate_range_min=12.0,
            rate_range_max=22.0,
            min_tenure_months=6,
            max_tenure_months=84,
            accepts_thin_file=True,
            priority_sectors=["micro_finance", "msme", "agriculture"],
            avg_processing_days=5,
            digital_application=True,
            competitiveness_score=0.55,
            approval_rate=0.80,
            customer_service_rating=0.70
        ))
        
        # NBFCs
        self._add_lender(LenderCriteria(
            lender_id="BAJAJ_FINSERV",
            lender_name="Bajaj Finserv",
            lender_type=LenderType.NBFC,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.BUSINESS,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.GOLD
            ],
            min_credit_score=700,
            preferred_credit_score=750,
            min_monthly_income=25000,
            min_annual_income=300000,
            min_employment_months=12,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=23,
            max_age=58,
            max_age_at_maturity=65,
            max_foir=0.50,
            max_dti=0.50,
            max_ltv=0.80,
            min_loan_amount=50000,
            max_loan_amount=25000000,
            base_interest_rate=11.5,
            rate_range_min=10.5,
            rate_range_max=20.0,
            min_tenure_months=12,
            max_tenure_months=96,
            accepts_thin_file=False,
            avg_processing_days=2,
            digital_application=True,
            competitiveness_score=0.78,
            approval_rate=0.65,
            customer_service_rating=0.78
        ))
        
        self._add_lender(LenderCriteria(
            lender_id="TATA_CAPITAL",
            lender_name="Tata Capital",
            lender_type=LenderType.NBFC,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.BUSINESS,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.HOME
            ],
            min_credit_score=675,
            preferred_credit_score=730,
            min_monthly_income=25000,
            min_annual_income=300000,
            min_employment_months=12,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=22,
            max_age=60,
            max_age_at_maturity=65,
            max_foir=0.55,
            max_dti=0.55,
            max_ltv=0.80,
            min_loan_amount=75000,
            max_loan_amount=30000000,
            base_interest_rate=11.0,
            rate_range_min=10.0,
            rate_range_max=19.0,
            min_tenure_months=12,
            max_tenure_months=180,
            accepts_thin_file=False,
            avg_processing_days=3,
            digital_application=True,
            competitiveness_score=0.75,
            approval_rate=0.68,
            customer_service_rating=0.80
        ))
        
        self._add_lender(LenderCriteria(
            lender_id="MUTHOOT",
            lender_name="Muthoot Finance",
            lender_type=LenderType.NBFC,
            supported_loan_types=[
                LoanTypeSupported.GOLD, LoanTypeSupported.PERSONAL,
                LoanTypeSupported.VEHICLE
            ],
            min_credit_score=600,
            preferred_credit_score=680,
            min_monthly_income=15000,
            min_annual_income=180000,
            min_employment_months=6,
            accepted_employment_types=["salaried", "self_employed", "business", "professional"],
            min_age=18,
            max_age=70,
            max_age_at_maturity=75,
            max_foir=0.60,
            max_dti=0.60,
            max_ltv=0.75,
            min_loan_amount=10000,
            max_loan_amount=10000000,
            base_interest_rate=12.0,
            rate_range_min=10.5,
            rate_range_max=18.0,
            min_tenure_months=6,
            max_tenure_months=60,
            accepts_thin_file=True,
            priority_sectors=["gold_loan"],
            avg_processing_days=1,
            digital_application=True,
            competitiveness_score=0.70,
            approval_rate=0.85,
            customer_service_rating=0.75
        ))
        
        # Add more regional and specialized lenders
        self._add_additional_lenders()
        
        logger.info(f"Initialized {len(self.lenders)} lenders in dynamic engine")
    
    def _add_additional_lenders(self):
        """Add additional regional and specialized lenders"""
        
        # Kotak Mahindra Bank
        self._add_lender(LenderCriteria(
            lender_id="KOTAK",
            lender_name="Kotak Mahindra Bank",
            lender_type=LenderType.PRIVATE_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.BUSINESS
            ],
            min_credit_score=710,
            preferred_credit_score=750,
            min_monthly_income=30000,
            min_annual_income=360000,
            min_employment_months=24,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=21,
            max_age=60,
            max_age_at_maturity=65,
            max_foir=0.50,
            max_dti=0.50,
            max_ltv=0.85,
            min_loan_amount=100000,
            max_loan_amount=40000000,
            base_interest_rate=10.50,
            rate_range_min=9.50,
            rate_range_max=17.0,
            min_tenure_months=12,
            max_tenure_months=240,
            accepts_thin_file=False,
            avg_processing_days=4,
            digital_application=True,
            competitiveness_score=0.80,
            approval_rate=0.70,
            customer_service_rating=0.82
        ))
        
        # IndusInd Bank
        self._add_lender(LenderCriteria(
            lender_id="INDUSIND",
            lender_name="IndusInd Bank",
            lender_type=LenderType.PRIVATE_SECTOR_BANK,
            supported_loan_types=[
                LoanTypeSupported.PERSONAL, LoanTypeSupported.HOME,
                LoanTypeSupported.VEHICLE, LoanTypeSupported.BUSINESS
            ],
            min_credit_score=700,
            preferred_credit_score=740,
            min_monthly_income=28000,
            min_annual_income=336000,
            min_employment_months=18,
            accepted_employment_types=["salaried", "self_employed", "professional"],
            min_age=21,
            max_age=60,
            max_age_at_maturity=65,
            max_foir=0.50,
            max_dti=0.50,
            max_ltv=0.80,
            min_loan_amount=100000,
            max_loan_amount=35000000,
            base_interest_rate=10.75,
            rate_range_min=9.75,
            rate_range_max=17.5,
            min_tenure_months=12,
            max_tenure_months=180,
            accepts_thin_file=False,
            avg_processing_days=5,
            digital_application=True,
            competitiveness_score=0.75,
            approval_rate=0.68,
            customer_service_rating=0.78
        ))
    
    def _add_lender(self, criteria: LenderCriteria):
        """Add a lender to the engine"""
        self.lenders[criteria.lender_id] = criteria
    
    def get_eligible_lenders(
        self,
        loan_type: LoanTypeSupported,
        credit_score: int,
        monthly_income: float,
        employment_months: int,
        age: int,
        employment_type: str,
        loan_amount: float,
        dti_ratio: float
    ) -> List[LenderCriteria]:
        """
        Get all eligible lenders based on applicant criteria
        
        Returns:
            List of eligible lenders sorted by competitiveness
        """
        eligible = []
        
        for lender in self.lenders.values():
            if self._is_eligible(
                lender, loan_type, credit_score, monthly_income,
                employment_months, age, employment_type, loan_amount, dti_ratio
            ):
                eligible.append(lender)
        
        # Sort by competitiveness score
        eligible.sort(key=lambda x: x.competitiveness_score, reverse=True)
        
        logger.info(f"Found {len(eligible)} eligible lenders for {loan_type}")
        return eligible
    
    def _is_eligible(
        self,
        lender: LenderCriteria,
        loan_type: LoanTypeSupported,
        credit_score: int,
        monthly_income: float,
        employment_months: int,
        age: int,
        employment_type: str,
        loan_amount: float,
        dti_ratio: float
    ) -> bool:
        """Check if applicant meets lender criteria"""
        
        # Check loan type support
        if loan_type not in lender.supported_loan_types:
            return False
        
        # Check credit score
        if credit_score < lender.min_credit_score:
            return False
        
        # Check income
        if monthly_income < lender.min_monthly_income:
            return False
        
        # Check employment
        if employment_months < lender.min_employment_months:
            return False
        
        if employment_type.lower() not in lender.accepted_employment_types:
            return False
        
        # Check age
        if age < lender.min_age or age > lender.max_age:
            return False
        
        # Check loan amount
        if loan_amount < lender.min_loan_amount or loan_amount > lender.max_loan_amount:
            return False
        
        # Check DTI
        if dti_ratio > lender.max_dti * 100:  # Convert to percentage
            return False
        
        return True
    
    def get_lender(self, lender_id: str) -> Optional[LenderCriteria]:
        """Get specific lender by ID"""
        return self.lenders.get(lender_id)
    
    def get_all_lenders(self) -> List[LenderCriteria]:
        """Get all lenders"""
        return list(self.lenders.values())
    
    def get_lenders_by_type(self, lender_type: LenderType) -> List[LenderCriteria]:
        """Get lenders by type"""
        return [l for l in self.lenders.values() if l.lender_type == lender_type]
    
    def update_lender_criteria(self, lender_id: str, updates: Dict):
        """Dynamically update lender criteria"""
        if lender_id in self.lenders:
            lender = self.lenders[lender_id]
            for key, value in updates.items():
                if hasattr(lender, key):
                    setattr(lender, key, value)
            logger.info(f"Updated criteria for {lender_id}")
    
    def export_lender_data(self) -> List[Dict]:
        """Export all lender data as JSON"""
        return [asdict(lender) for lender in self.lenders.values()]


# Global instance
dynamic_lender_engine = DynamicLenderEngine()
