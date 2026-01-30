"""Configuration module for IPO Monitor."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)


class Config:
    """Configuration settings for IPO Monitor."""
    
    # Finnhub API
    FINNHUB_API_KEY: str = os.getenv('FINNHUB_API_KEY', '')
    FINNHUB_BASE_URL: str = 'https://finnhub.io/api/v1'
    
    # Gmail SMTP settings
    GMAIL_ADDRESS: str = os.getenv('GMAIL_ADDRESS', '')
    GMAIL_APP_PASSWORD: str = os.getenv('GMAIL_APP_PASSWORD', '')
    RECIPIENT_EMAIL: str = os.getenv('RECIPIENT_EMAIL', '')
    SMTP_SERVER: str = 'smtp.gmail.com'
    SMTP_PORT: int = 587
    
    # IPO Threshold (in USD)
    IPO_THRESHOLD: float = float(os.getenv('IPO_THRESHOLD', '200000000'))
    
    @classmethod
    def validate(cls) -> list[str]:
        """Validate that all required configuration is set."""
        errors = []
        
        if not cls.FINNHUB_API_KEY or cls.FINNHUB_API_KEY == 'your_finnhub_api_key_here':
            errors.append("FINNHUB_API_KEY is not configured")
        
        if not cls.GMAIL_ADDRESS or cls.GMAIL_ADDRESS == 'your_email@gmail.com':
            errors.append("GMAIL_ADDRESS is not configured")
            
        if not cls.GMAIL_APP_PASSWORD or cls.GMAIL_APP_PASSWORD == 'your_app_password_here':
            errors.append("GMAIL_APP_PASSWORD is not configured")
            
        if not cls.RECIPIENT_EMAIL or cls.RECIPIENT_EMAIL == 'your_email@gmail.com':
            errors.append("RECIPIENT_EMAIL is not configured")
            
        return errors
