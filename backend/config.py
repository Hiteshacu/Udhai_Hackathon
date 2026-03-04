"""
Configuration module for Aadhaar Trends Analysis Application
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # Base paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR.parent  # Points to IEEE folder
    CACHE_DIR = BASE_DIR / "cache"
    STATIC_DIR = BASE_DIR / "static"
    IMAGES_DIR = STATIC_DIR / "images"
    
    # Data paths
    BIOMETRIC_DIR = DATA_DIR / "api_data_aadhar_biometric" / "api_data_aadhar_biometric"
    DEMOGRAPHIC_DIR = DATA_DIR / "api_data_aadhar_demographic" / "api_data_aadhar_demographic"
    ENROLMENT_DIR = DATA_DIR / "api_data_aadhar_enrolment" / "api_data_aadhar_enrolment"
    
    # API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    PORT = int(os.getenv("PORT", 5000))
    
    # Cache settings
    CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
    CACHE_FILE = CACHE_DIR / "processed_data.pkl"
    
    # Visualization settings
    DPI = 150
    FIGURE_SIZE = (12, 6)
    COLOR_PALETTE = "husl"
    
    # Ensure directories exist
    @classmethod
    def init_app(cls):
        """Initialize application directories"""
        cls.CACHE_DIR.mkdir(exist_ok=True)
        cls.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
