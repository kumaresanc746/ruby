"""
Configuration file for the Online Examination Platform
"""
import os
from datetime import timedelta

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # MongoDB Configuration
    MONGO_URI = os.environ.get('MONGO_URI') or 'mongodb://localhost:27017/online_exam_system'
    
    # Session Configuration
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = False
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    
    # File Upload Configuration
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}
    
    # Exam Configuration
    DEFAULT_EXAM_DURATION = 60  # minutes
    
    # Question Types
    QUESTION_TYPES = ['mcq', 'true_false', 'short_answer', 'fill_blank']
    
    # Default Universities (can be customized)
    DEFAULT_UNIVERSITIES = [
        'Anna University',
        'Bharathiar University',
        'Madras University',
        'Bharathidasan University',
        'Periyar University',
        'Other'
    ]
    
    # AI Configuration (Optional - for enhanced PDF extraction)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY') or None
    USE_AI_EXTRACTION = False  # Set to True if you have OpenAI API key

