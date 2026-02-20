import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
    MONGODB_DB = os.getenv('MONGODB_DB', 'neuroeval')
    # Use absolute path for uploads folder
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', os.path.join(BASE_DIR, 'uploads'))
    MAX_UPLOAD_SIZE = int(os.getenv('MAX_UPLOAD_SIZE', 104857600))  # 100MB
    ALLOWED_EXTENSIONS = {'mp4', 'webm', 'mp3', 'wav'}
    
    # ML Model paths
    EMOTION_MODEL = 'fer2013'
    GAZE_WINDOW_SIZE = 30  # frames
    AUDIO_WINDOW_SIZE = 3  # seconds
    FUSION_WINDOW_SIZE = 5  # seconds
    
    # Processing settings
    FRAME_SAMPLE_RATE = 2  # Process every Nth frame
    DTW_WINDOW_SIZE = 10  # seconds for lip-sync analysis


