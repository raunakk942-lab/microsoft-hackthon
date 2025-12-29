"""
Audit Logging Service
Comprehensive audit trail for compliance and security
"""

import logging
import json
from datetime import datetime
from typing import Dict, Optional, Any
from backend.models.schemas import AuditLog
import uuid

logger = logging.getLogger(__name__)


class AuditLogger:
    """
    Audit logging service for compliance tracking
    Logs all significant operations for regulatory compliance
    """
    
    def __init__(self, log_file: str = "backend/logs/audit.log"):
        self.log_file = log_file
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup audit logger"""
        self.audit_logger = logging.getLogger("audit")
        self.audit_logger.setLevel(logging.INFO)
        
        # Create file handler
        try:
            handler = logging.FileHandler(self.log_file)
            handler.setLevel(logging.INFO)
            
            # Create formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            
            self.audit_logger.addHandler(handler)
        except Exception as e:
            logger.error(f"Failed to setup audit logger: {str(e)}")
    
    def log_application_submitted(
        self,
        application_id: str,
        user_id: Optional[str],
        request_data: Dict[str, Any],
        ip_address: Optional[str] = None
    ):
        """Log loan application submission"""
        audit_log = AuditLog(
            log_id=self._generate_log_id(),
            timestamp=datetime.now(),
            application_id=application_id,
            user_id=user_id,
            action="ApplicationSubmitted",
            module="API",
            request_data=self._sanitize_data(request_data),
            ip_address=ip_address,
            status="Success",
            compliance_flag=True
        )
        
        self._write_log(audit_log)
    
    def log_eligibility_check(
        self,
        application_id: str,
        user_id: Optional[str],
        response_data: Dict[str, Any],
        status: str = "Success"
    ):
        """Log eligibility check"""
        audit_log = AuditLog(
            log_id=self._generate_log_id(),
            timestamp=datetime.now(),
            application_id=application_id,
            user_id=user_id,
            action="EligibilityChecked",
            module="EligibilityEngine",
            response_data=self._sanitize_data(response_data),
            status=status,
            compliance_flag=True
        )
        
        self._write_log(audit_log)
    
    def log_kyc_verification(
        self,
        application_id: str,
        user_id: Optional[str],
        kyc_status: str,
        verification_details: Dict[str, Any]
    ):
        """Log KYC verification"""
        audit_log = AuditLog(
            log_id=self._generate_log_id(),
            timestamp=datetime.now(),
            application_id=application_id,
            user_id=user_id,
            action="KYCVerification",
            module="KYCValidator",
            response_data=verification_details,
            status=kyc_status,
            compliance_flag=True
        )
        
        self._write_log(audit_log)
    
    def log_fraud_detection(
        self,
        application_id: str,
        user_id: Optional[str],
        fraud_result: Dict[str, Any]
    ):
        """Log fraud detection"""
        audit_log = AuditLog(
            log_id=self._generate_log_id(),
            timestamp=datetime.now(),
            application_id=application_id,
            user_id=user_id,
            action="FraudDetection",
            module="FraudDetector",
            response_data=fraud_result,
            status="Completed",
            compliance_flag=True
        )
        
        self._write_log(audit_log)
    
    def log_authentication(
        self,
        user_id: str,
        action: str,
        status: str,
        ip_address: Optional[str] = None
    ):
        """Log authentication events"""
        audit_log = AuditLog(
            log_id=self._generate_log_id(),
            timestamp=datetime.now(),
            application_id="N/A",
            user_id=user_id,
            action=action,
            module="Authentication",
            ip_address=ip_address,
            status=status,
            compliance_flag=False
        )
        
        self._write_log(audit_log)
    
    def log_api_access(
        self,
        user_id: Optional[str],
        endpoint: str,
        method: str,
        status_code: int,
        ip_address: Optional[str] = None
    ):
        """Log API access"""
        audit_log = AuditLog(
            log_id=self._generate_log_id(),
            timestamp=datetime.now(),
            application_id="N/A",
            user_id=user_id,
            action=f"APIAccess:{method}:{endpoint}",
            module="API",
            ip_address=ip_address,
            status="Success" if status_code < 400 else "Failed",
            compliance_flag=False
        )
        
        self._write_log(audit_log)
    
    def log_error(
        self,
        application_id: str,
        user_id: Optional[str],
        module: str,
        error_message: str,
        error_details: Optional[Dict] = None
    ):
        """Log errors"""
        audit_log = AuditLog(
            log_id=self._generate_log_id(),
            timestamp=datetime.now(),
            application_id=application_id,
            user_id=user_id,
            action="Error",
            module=module,
            error_message=error_message,
            request_data=error_details,
            status="Error",
            compliance_flag=True
        )
        
        self._write_log(audit_log)
    
    def _write_log(self, audit_log: AuditLog):
        """Write audit log to file and database"""
        try:
            # Write to log file
            log_data = audit_log.dict()
            self.audit_logger.info(json.dumps(log_data, default=str))
            
            # In production: Also write to database for querying
            # db.audit_logs.insert_one(log_data)
            
        except Exception as e:
            logger.error(f"Failed to write audit log: {str(e)}")
    
    def _generate_log_id(self) -> str:
        """Generate unique log ID"""
        return f"LOG{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"
    
    def _sanitize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize sensitive data before logging
        Remove or mask PII and sensitive information
        """
        if not data:
            return {}
        
        sanitized = data.copy()
        
        # Fields to mask
        sensitive_fields = [
            'pan_number', 'aadhaar_number_masked', 'mobile_number',
            'email', 'account_number_masked', 'password', 'token'
        ]
        
        for field in sensitive_fields:
            if field in sanitized:
                if field == 'mobile_number':
                    # Mask mobile: XXXXXX1234
                    sanitized[field] = f"XXXXXX{str(sanitized[field])[-4:]}"
                elif field == 'email':
                    # Mask email: a****@domain.com
                    email = str(sanitized[field])
                    parts = email.split('@')
                    if len(parts) == 2:
                        sanitized[field] = f"{parts[0][0]}****@{parts[1]}"
                else:
                    sanitized[field] = "***MASKED***"
        
        return sanitized


# Singleton instance
audit_logger = AuditLogger()
