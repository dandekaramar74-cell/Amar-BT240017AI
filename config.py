import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-decision-intelligence-key-2026'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f"sqlite:///{os.path.join(BASE_DIR, 'decision_platform.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    DEFAULT_CURRENCY = '₹'
    
    # ML & Alert threshold configs
    LOW_MARGIN_THRESHOLD = 0.20       # Alert if margin is below 20%
    HIGH_EXPENSE_RATIO = 0.70        # Alert if expenses exceed 70% of revenue
    FORECAST_HORIZON_MONTHS = 3       # Predict up to 3 months ahead
