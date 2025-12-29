"""
Voice Service for Yoursaathi Assistant
Speech-to-Text and Text-to-Speech capabilities
Uses Web Speech API on frontend, with backend fallback options
"""

import logging
import base64
import json
from typing import Optional, Dict
from io import BytesIO

logger = logging.getLogger(__name__)


class VoiceService:
    """
    Voice interaction service
    Handles TTS and STT for the Yoursaathi assistant
    """
    
    def __init__(self):
        self.tts_engine = "browser"  # Default to browser-based TTS
        self.stt_engine = "browser"  # Default to browser-based STT
        
        # Voice settings - Optimized for clarity and professional sound
        self.voice_settings = {
            "language": "en-IN",  # Indian English
            "rate": 1.1,          # Slightly faster for energetic feel
            "pitch": 1.15,        # Higher pitch for friendlier, more engaging voice
            "volume": 1.0         # Full volume for clear audio
        }
        
        logger.info("Voice service initialized (browser-based)")
    
    def prepare_tts_response(
        self,
        text: str,
        voice_settings: Optional[Dict] = None
    ) -> Dict:
        """
        Prepare text-to-speech response metadata
        Browser will handle actual TTS
        
        Args:
            text: Text to speak
            voice_settings: Optional voice customization (rate, pitch, volume)
            
        Returns:
            Dictionary with TTS instructions including enhanced audio settings
        """
        settings = {**self.voice_settings, **(voice_settings or {})}
        
        # Clean text for better speech
        speech_text = self._prepare_text_for_speech(text)
        
        return {
            "tts_enabled": True,
            "text": speech_text,
            "original_text": text,
            "voice_settings": settings,
            "engine": "browser",
            "ssml_enabled": False  # Could add SSML support later
        }
    
    def _prepare_text_for_speech(self, text: str) -> str:
        """
        Clean and prepare text for natural speech synthesis
        
        Args:
            text: Original text
            
        Returns:
            Speech-optimized text
        """
        # Remove markdown formatting
        speech_text = text.replace("**", "")
        speech_text = speech_text.replace("*", "")
        speech_text = speech_text.replace("#", "")
        speech_text = speech_text.replace("•", "")
        speech_text = speech_text.replace("✅", "Good news!")
        speech_text = speech_text.replace("❌", "Unfortunately,")
        speech_text = speech_text.replace("⚠️", "Please note:")
        speech_text = speech_text.replace("🎉", "Congratulations!")
        speech_text = speech_text.replace("💡", "Tip:")
        speech_text = speech_text.replace("📊", "Here's a comparison:")
        speech_text = speech_text.replace("📄", "Documents:")
        speech_text = speech_text.replace("⏱️", "Timeline:")
        
        # Convert currency to spoken form
        speech_text = speech_text.replace("₹", "rupees ")
        
        # Simplify for voice (remove excessive formatting)
        lines = speech_text.split("\n")
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith("---"):
                cleaned_lines.append(line)
        
        speech_text = " ".join(cleaned_lines)
        
        # Add pauses for better comprehension
        speech_text = speech_text.replace(". ", ". ... ")
        speech_text = speech_text.replace("! ", "! ... ")
        speech_text = speech_text.replace("? ", "? ... ")
        
        return speech_text
    
    def validate_audio_input(self, audio_data: str) -> bool:
        """
        Validate audio input from client
        
        Args:
            audio_data: Base64 encoded audio
            
        Returns:
            True if valid
        """
        try:
            # Basic validation
            if not audio_data:
                return False
            
            # Check if it's valid base64
            base64.b64decode(audio_data)
            return True
            
        except Exception as e:
            logger.error(f"Audio validation error: {str(e)}")
            return False
    
    def get_supported_languages(self) -> list:
        """Get list of supported languages for voice"""
        return [
            {"code": "en-IN", "name": "English (India)"},
            {"code": "hi-IN", "name": "Hindi"},
            {"code": "ta-IN", "name": "Tamil"},
            {"code": "te-IN", "name": "Telugu"},
            {"code": "bn-IN", "name": "Bengali"},
            {"code": "mr-IN", "name": "Marathi"},
            {"code": "kn-IN", "name": "Kannada"},
            {"code": "gu-IN", "name": "Gujarati"},
            {"code": "ml-IN", "name": "Malayalam"},
            {"code": "pa-IN", "name": "Punjabi"}
        ]
    
    def update_voice_settings(self, settings: Dict):
        """Update voice settings"""
        self.voice_settings.update(settings)
        logger.info(f"Updated voice settings: {settings}")
    
    def create_voice_enabled_response(
        self,
        text: str,
        metadata: Dict,
        voice_enabled: bool = True
    ) -> Dict:
        """
        Create a complete voice-enabled response
        
        Args:
            text: Response text
            metadata: Additional response metadata
            voice_enabled: Whether to enable voice
            
        Returns:
            Complete response with voice instructions
        """
        response = {
            "text": text,
            "metadata": metadata
        }
        
        if voice_enabled:
            tts_data = self.prepare_tts_response(text)
            response["voice"] = tts_data
        
        return response


# Global instance
voice_service = VoiceService()
