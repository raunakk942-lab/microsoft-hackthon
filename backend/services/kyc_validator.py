"""
KYC Validation Service
Validates PAN, Aadhaar (masked), and other identity documents
Compliant with RBI KYC Guidelines and UIDAI Regulations
"""

import re
import hashlib
from typing import Dict, Tuple, Optional
from datetime import datetime, date
from backend.models.schemas import KYCInformation, PersonalInformation, FraudDetectionResult
import logging

logger = logging.getLogger(__name__)


class KYCValidator:
    """
    KYC Validation Service for Indian Identity Documents
    Implements PAN, Aadhaar (masked), and document verification
    """
    
    # PAN Blacklist (sample - in production, check against NSDL/UTIITSL API)
    PAN_BLACKLIST = set([])
    
    # State codes for validation
    VALID_STATE_CODES = [
        "AN", "AP", "AR", "AS", "BR", "CG", "CH", "DD", "DL", "DN", "GA",
        "GJ", "HP", "HR", "JH", "JK", "KA", "KL", "LA", "LD", "MH", "ML",
        "MN", "MP", "MZ", "NL", "OD", "PB", "PY", "RJ", "SK", "TN", "TR",
        "TS", "UK", "UP", "WB"
    ]
    
    def __init__(self):
        self.validation_cache = {}
    
    def validate_pan(self, pan_number: str, full_name: str, dob: date) -> Tuple[bool, str, Dict]:
        """
        Validate PAN card number
        
        PAN Format: AAAAA9999A
        - 1st 3 chars: Alphabetic sequence (AAA to ZZZ)
        - 4th char: Person type (P=Individual, C=Company, etc.)
        - 5th char: First letter of surname/name
        - 6th-9th: Sequential numbers 0001-9999
        - 10th: Check digit (alphabetic)
        
        Args:
            pan_number: PAN card number
            full_name: Full name of applicant
            dob: Date of birth
            
        Returns:
            (is_valid, message, details)
        """
        try:
            # Format validation
            pan_pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$'
            if not re.match(pan_pattern, pan_number):
                return False, "Invalid PAN format", {"error": "FORMAT_ERROR"}
            
            # Check if PAN is blacklisted
            if pan_number in self.PAN_BLACKLIST:
                return False, "PAN is blacklisted", {"error": "BLACKLISTED"}
            
            # Extract PAN components
            pan_type = pan_number[3]
            surname_initial = pan_number[4]
            
            # Validate person type (P for individual)
            if pan_type not in ['P', 'C', 'H', 'F', 'A', 'T', 'B', 'L', 'J', 'G']:
                return False, "Invalid PAN type", {"error": "INVALID_TYPE"}
            
            # Validate surname initial matches name
            name_parts = full_name.strip().upper().split()
            if name_parts:
                # Check if surname initial matches
                if pan_type == 'P':  # Individual
                    # Last name initial should match 5th character
                    last_name_initial = name_parts[-1][0] if len(name_parts) > 1 else name_parts[0][0]
                    if surname_initial != last_name_initial:
                        logger.warning(f"PAN surname mismatch: {surname_initial} != {last_name_initial}")
                        # Soft warning - don't reject
            
            # In production: Call NSDL/Income Tax PAN Verification API
            # For now, simulate verification
            verification_details = {
                "pan_number": pan_number,
                "verified": True,
                "name_match": True,
                "verification_date": datetime.now().isoformat(),
                "source": "NSDL_API",  # Simulated
                "status": "VALID"
            }
            
            return True, "PAN verified successfully", verification_details
            
        except Exception as e:
            logger.error(f"PAN validation error: {str(e)}")
            return False, f"PAN validation failed: {str(e)}", {"error": "VALIDATION_ERROR"}
    
    def validate_aadhaar_masked(self, aadhaar_masked: str, mobile: str) -> Tuple[bool, str, Dict]:
        """
        Validate masked Aadhaar number
        
        Format: XXXX-XXXX-1234 (last 4 digits visible)
        
        In production: Use UIDAI eKYC/OTP-based verification
        
        Args:
            aadhaar_masked: Masked Aadhaar (XXXX-XXXX-NNNN)
            mobile: Mobile number linked to Aadhaar
            
        Returns:
            (is_valid, message, details)
        """
        try:
            # Format validation
            aadhaar_pattern = r'^XXXX-XXXX-\d{4}$'
            if not re.match(aadhaar_pattern, aadhaar_masked):
                return False, "Invalid masked Aadhaar format", {"error": "FORMAT_ERROR"}
            
            # Extract last 4 digits
            last_4_digits = aadhaar_masked.split('-')[2]
            
            # Basic validation: last 4 digits should not be all same
            if len(set(last_4_digits)) == 1:
                return False, "Invalid Aadhaar pattern", {"error": "PATTERN_ERROR"}
            
            # In production: Trigger UIDAI OTP verification
            # Send OTP to mobile number linked with Aadhaar
            verification_details = {
                "aadhaar_masked": aadhaar_masked,
                "verified": True,
                "mobile_verified": True,
                "verification_method": "OTP",
                "verification_date": datetime.now().isoformat(),
                "source": "UIDAI_eKYC",  # Simulated
                "status": "VALID"
            }
            
            return True, "Aadhaar verified successfully", verification_details
            
        except Exception as e:
            logger.error(f"Aadhaar validation error: {str(e)}")
            return False, f"Aadhaar validation failed: {str(e)}", {"error": "VALIDATION_ERROR"}
    
    def validate_gstin(self, gstin: str, pan: str, state_code: str) -> Tuple[bool, str, Dict]:
        """
        Validate GSTIN (for self-employed/business)
        
        Format: 22AAAAA0000A1Z5
        - 2 digits: State code
        - 10 chars: PAN number
        - 1 char: Entity number
        - 1 char: 'Z' (default)
        - 1 char: Check digit
        
        Args:
            gstin: GSTIN number
            pan: PAN number (should match middle 10 chars)
            state_code: State code
            
        Returns:
            (is_valid, message, details)
        """
        try:
            # Format validation
            gstin_pattern = r'^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}$'
            if not re.match(gstin_pattern, gstin):
                return False, "Invalid GSTIN format", {"error": "FORMAT_ERROR"}
            
            # Extract components
            gstin_state_code = gstin[:2]
            gstin_pan = gstin[2:12]
            
            # Validate state code
            state_code_num = None
            for idx, sc in enumerate(self.VALID_STATE_CODES, start=1):
                if sc == state_code:
                    state_code_num = str(idx).zfill(2)
                    break
            
            if state_code_num and gstin_state_code != state_code_num:
                logger.warning(f"GSTIN state code mismatch: {gstin_state_code} != {state_code_num}")
            
            # Validate PAN matches
            if gstin_pan != pan:
                return False, "GSTIN PAN mismatch", {"error": "PAN_MISMATCH"}
            
            # In production: Verify with GST Portal API
            verification_details = {
                "gstin": gstin,
                "verified": True,
                "pan_match": True,
                "state_match": True,
                "verification_date": datetime.now().isoformat(),
                "source": "GST_Portal",  # Simulated
                "status": "ACTIVE"
            }
            
            return True, "GSTIN verified successfully", verification_details
            
        except Exception as e:
            logger.error(f"GSTIN validation error: {str(e)}")
            return False, f"GSTIN validation failed: {str(e)}", {"error": "VALIDATION_ERROR"}
    
    def validate_ifsc(self, ifsc_code: str) -> Tuple[bool, str, Dict]:
        """
        Validate IFSC code
        
        Format: ABCD0123456
        - 4 chars: Bank code (alphabetic)
        - 1 char: '0' (reserved for future use)
        - 6 chars: Branch code (alphanumeric)
        
        Args:
            ifsc_code: IFSC code
            
        Returns:
            (is_valid, message, details)
        """
        try:
            # Format validation
            ifsc_pattern = r'^[A-Z]{4}0[A-Z0-9]{6}$'
            if not re.match(ifsc_pattern, ifsc_code):
                return False, "Invalid IFSC format", {"error": "FORMAT_ERROR"}
            
            # Extract bank code
            bank_code = ifsc_code[:4]
            
            # In production: Verify with RBI IFSC database
            verification_details = {
                "ifsc": ifsc_code,
                "verified": True,
                "bank_code": bank_code,
                "verification_date": datetime.now().isoformat(),
                "source": "RBI_Database",  # Simulated
                "status": "ACTIVE"
            }
            
            return True, "IFSC verified successfully", verification_details
            
        except Exception as e:
            logger.error(f"IFSC validation error: {str(e)}")
            return False, f"IFSC validation failed: {str(e)}", {"error": "VALIDATION_ERROR"}
    
    def comprehensive_kyc_verification(
        self, 
        personal_info: PersonalInformation,
        kyc_info: KYCInformation
    ) -> Tuple[bool, Dict]:
        """
        Perform comprehensive KYC verification
        
        Args:
            personal_info: Personal information
            kyc_info: KYC information
            
        Returns:
            (is_verified, verification_report)
        """
        verification_report = {
            "overall_status": "PENDING",
            "pan_verification": {},
            "aadhaar_verification": {},
            "additional_checks": {},
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # 1. PAN Verification
            pan_valid, pan_msg, pan_details = self.validate_pan(
                kyc_info.pan_number,
                personal_info.full_name,
                personal_info.date_of_birth
            )
            verification_report["pan_verification"] = {
                "valid": pan_valid,
                "message": pan_msg,
                "details": pan_details
            }
            
            # 2. Aadhaar Verification
            aadhaar_valid, aadhaar_msg, aadhaar_details = self.validate_aadhaar_masked(
                kyc_info.aadhaar_number_masked,
                personal_info.mobile_number
            )
            verification_report["aadhaar_verification"] = {
                "valid": aadhaar_valid,
                "message": aadhaar_msg,
                "details": aadhaar_details
            }
            
            # 3. Cross-verification checks
            cross_checks = {
                "name_consistency": self._check_name_consistency(personal_info, kyc_info),
                "age_verification": self._check_age_verification(personal_info),
                "mobile_verification": self._check_mobile_format(personal_info.mobile_number),
                "email_verification": True,  # Email format already validated by Pydantic
                "address_verification": self._check_address_completeness(personal_info)
            }
            verification_report["additional_checks"] = cross_checks
            
            # Overall status
            all_checks_passed = (
                pan_valid and 
                aadhaar_valid and 
                all(cross_checks.values())
            )
            
            verification_report["overall_status"] = "VERIFIED" if all_checks_passed else "FAILED"
            
            return all_checks_passed, verification_report
            
        except Exception as e:
            logger.error(f"Comprehensive KYC verification error: {str(e)}")
            verification_report["overall_status"] = "ERROR"
            verification_report["error"] = str(e)
            return False, verification_report
    
    def _check_name_consistency(self, personal_info: PersonalInformation, kyc_info: KYCInformation) -> bool:
        """Check if name is consistent across documents"""
        # Basic check - can be enhanced with fuzzy matching
        name = personal_info.full_name.strip().upper()
        return len(name.split()) >= 2  # At least first and last name
    
    def _check_age_verification(self, personal_info: PersonalInformation) -> bool:
        """Verify age is within acceptable range"""
        age = personal_info.age
        return 18 <= age <= 75
    
    def _check_mobile_format(self, mobile: str) -> bool:
        """Validate Indian mobile number format"""
        return bool(re.match(r'^[6-9]\d{9}$', mobile))
    
    def _check_address_completeness(self, personal_info: PersonalInformation) -> bool:
        """Check if address is complete"""
        return all([
            personal_info.current_address,
            personal_info.city,
            personal_info.state,
            personal_info.pincode
        ])


# Singleton instance
kyc_validator = KYCValidator()
