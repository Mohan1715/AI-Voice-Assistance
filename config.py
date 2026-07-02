import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration settings for AI Voice Assistant"""
    
    # Base directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Secret key for session management
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///assistant.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Google Gemini API Configuration
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY') or ''
    GEMINI_MODEL = 'gemini-pro'
    
    # Weather API Configuration
    WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY') or ''
    WEATHER_API_URL = 'http://api.openweathermap.org/data/2.5/weather'
    
    # News API Configuration
    NEWS_API_KEY = os.environ.get('NEWS_API_KEY') or ''
    NEWS_API_URL = 'https://newsapi.org/v2/top-headlines'
    
    # Email Configuration
    EMAIL_HOST = os.environ.get('EMAIL_HOST') or 'smtp.gmail.com'
    EMAIL_PORT = int(os.environ.get('EMAIL_PORT') or 587)
    EMAIL_USER = os.environ.get('EMAIL_USER') or ''
    EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD') or ''
    
    # Speech Recognition Configuration
    SPEECH_RECOGNITION_ENGINE = 'google'  # Options: google, whisper, sphinx
    SPEECH_LANGUAGE = 'en-US'
    SPEECH_TIMEOUT = 5
    
    # Text-to-Speech Configuration
    TTS_ENGINE = 'pyttsx3'  # Options: pyttsx3, gtts, edge
    TTS_VOICE_RATE = 150
    TTS_VOICE_VOLUME = 0.9
    TTS_VOICE_GENDER = 'male'  # Options: male, female
    
    # Supported Languages
    SUPPORTED_LANGUAGES = {
        'english': 'en-US',
        'hindi': 'hi-IN',
        'kannada': 'kn-IN',
        'tamil': 'ta-IN',
        'telugu': 'te-IN'
    }
    
    # Application Paths
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_DIR = os.path.join(BASE_DIR, 'database')
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
    
    # File Upload Configuration
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'mp3', 'wav'}
    
    # Security Configuration
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
    
    # Logging Configuration
    LOG_LEVEL = 'INFO'
    LOG_FILE = os.path.join(BASE_DIR, 'logs', 'assistant.log')
    
    # Feature Flags
    ENABLE_WAKE_WORD = True
    WAKE_WORD = 'jarvis'
    ENABLE_FACE_RECOGNITION = False
    ENABLE_SMART_HOME = False
    
    # System Applications (Windows paths)
    APPLICATIONS = {
        'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        'vscode': r'C:\Users\s1805\AppData\Local\Programs\Microsoft VS Code\Code.exe',
        'notepad': r'C:\Windows\System32\notepad.exe',
        'calculator': r'C:\Windows\System32\calc.exe',
        'spotify': r'C:\Users\s1805\AppData\Roaming\Spotify\Spotify.exe',
        'whatsapp': r'C:\Users\s1805\AppData\Local\WhatsApp\WhatsApp.exe',
        'cmd': r'C:\Windows\System32\cmd.exe',
        'explorer': r'C:\Windows\explorer.exe'
    }
    
    @staticmethod
    def init_app(app):
        """Initialize application with configuration"""
        # Create necessary directories
        os.makedirs(Config.DATABASE_DIR, exist_ok=True)
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(os.path.dirname(Config.LOG_FILE), exist_ok=True)
