"""
Trained ML Models Loader
Loads the trained scikit-learn models for loan approval prediction
"""

import logging
import joblib
import os
from typing import Dict, Optional, Tuple
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class TrainedMLModels:
    """Load and use trained ML models for loan approval"""
    
    def __init__(self):
        self.models_loaded = False
        self.lr_model = None
        self.rf_model = None
        self.gb_model = None
        self.scaler = None
        self.encoders = None
        self.models_dir = "backend/ml_training/models"
        
        # Try to load models
        self._load_models()
    
    def _load_models(self):
        """Load trained models from disk"""
        try:
            if not os.path.exists(self.models_dir):
                logger.warning(f"Models directory not found: {self.models_dir}")
                return
            
            # Load models
            lr_path = os.path.join(self.models_dir, "loan_approval_lr.pkl")
            rf_path = os.path.join(self.models_dir, "loan_approval_rf.pkl")
            gb_path = os.path.join(self.models_dir, "loan_approval_gb.pkl")
            scaler_path = os.path.join(self.models_dir, "feature_scaler.pkl")
            encoder_path = os.path.join(self.models_dir, "encoders.pkl")
            
            if all(os.path.exists(p) for p in [lr_path, rf_path, gb_path, scaler_path, encoder_path]):
                self.lr_model = joblib.load(lr_path)
                self.rf_model = joblib.load(rf_path)
                self.gb_model = joblib.load(gb_path)
                self.scaler = joblib.load(scaler_path)
                self.encoders = joblib.load(encoder_path)
                self.models_loaded = True
                logger.info("Successfully loaded trained ML models")
            else:
                logger.warning("Some model files missing, models not loaded")
        
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            self.models_loaded = False
    
    def predict_approval(
        self,
        age: int,
        employment_type: str,
        years_employed: int,
        annual_income: float,
        cibil_score: int,
        loan_type: str,
        loan_amount: float,
        existing_emi: float
    ) -> Tuple[bool, float, Dict]:
        """
        Predict loan approval using trained models
        
        Returns:
            (approved, probability, details)
        """
        if not self.models_loaded:
            # Fall back to rule-based system
            return self._rule_based_prediction(
                age, annual_income, cibil_score, loan_amount, existing_emi
            )
        
        try:
            # Prepare features
            monthly_income = annual_income / 12
            proposed_emi = loan_amount * 0.02  # Approx 2% of loan amount
            total_emi = existing_emi + proposed_emi
            foir = total_emi / monthly_income if monthly_income > 0 else 1.0
            
            # Encode categorical variables
            employment_encoded = self._encode_employment(employment_type)
            loan_type_encoded = self._encode_loan_type(loan_type)
            
            # Create feature array
            features = np.array([[
                age,
                years_employed,
                annual_income,
                cibil_score,
                loan_amount,
                existing_emi,
                foir,
                employment_encoded,
                loan_type_encoded
            ]])
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Get predictions from all models
            lr_prob = self.lr_model.predict_proba(features_scaled)[0][1]
            rf_prob = self.rf_model.predict_proba(features_scaled)[0][1]
            gb_prob = self.gb_model.predict_proba(features_scaled)[0][1]
            
            # Ensemble prediction (weighted average)
            ensemble_prob = float(lr_prob * 0.3 + rf_prob * 0.4 + gb_prob * 0.3)
            approved = bool(ensemble_prob >= 0.5)
            
            details = {
                "model": "ensemble",
                "lr_probability": float(lr_prob),
                "rf_probability": float(rf_prob),
                "gb_probability": float(gb_prob),
                "ensemble_probability": float(ensemble_prob),
                "foir": float(foir),
                "confidence": "high" if abs(ensemble_prob - 0.5) > 0.3 else "moderate"
            }
            
            logger.info(f"ML Prediction: Approved={approved}, Probability={ensemble_prob:.2f}")
            return approved, float(ensemble_prob), details
            
        except Exception as e:
            logger.error(f"Error in ML prediction: {e}")
            # Fall back to rule-based
            return self._rule_based_prediction(
                age, annual_income, cibil_score, loan_amount, existing_emi
            )
    
    def _encode_employment(self, employment_type: str) -> int:
        """Encode employment type"""
        if not self.models_loaded:
            mapping = {"Business": 0, "Salaried": 1, "Self-Employed": 2}
            return mapping.get(employment_type, 1)
        
        try:
            le = self.encoders["employment"]
            if employment_type in le.classes_:
                return le.transform([employment_type])[0]
            return 1  # Default to Salaried
        except:
            return 1
    
    def _encode_loan_type(self, loan_type: str) -> int:
        """Encode loan type"""
        if not self.models_loaded:
            mapping = {"Business Loan": 0, "Education Loan": 1, "Home Loan": 2, "Personal Loan": 3, "Vehicle Loan": 4}
            return mapping.get(loan_type, 3)
        
        try:
            le = self.encoders["loan_type"]
            if loan_type in le.classes_:
                return le.transform([loan_type])[0]
            return 3  # Default to Personal Loan
        except:
            return 3
    
    def _rule_based_prediction(
        self,
        age: int,
        annual_income: float,
        cibil_score: int,
        loan_amount: float,
        existing_emi: float
    ) -> Tuple[bool, float, Dict]:
        """
        Simple rule-based prediction when ML models unavailable
        """
        score = 0
        
        # Age check
        if 23 <= age <= 60:
            score += 15
        
        # Income check
        if annual_income >= 300000:
            score += 20
        
        # Credit score check
        if cibil_score >= 750:
            score += 30
        elif cibil_score >= 700:
            score += 20
        elif cibil_score >= 650:
            score += 10
        
        # FOIR check
        monthly_income = annual_income / 12
        proposed_emi = loan_amount * 0.02
        foir = (existing_emi + proposed_emi) / monthly_income if monthly_income > 0 else 1.0
        
        if foir <= 0.35:
            score += 20
        elif foir <= 0.50:
            score += 10
        
        # Convert score to probability
        probability = min(score / 100.0, 1.0)
        approved = score >= 50
        
        details = {
            "model": "rule-based",
            "score": score,
            "foir": float(foir),
            "confidence": "low"
        }
        
        return approved, probability, details


# Global instance
trained_ml_models = TrainedMLModels()
