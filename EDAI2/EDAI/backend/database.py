from pymongo import MongoClient
from config import Config
from datetime import datetime

client = None
db = None

def init_db(app):
    """Initialize MongoDB connection"""
    global client, db
    client = MongoClient(app.config['MONGODB_URI'])
    db = client[app.config['MONGODB_DB']]
    
    # Create indexes for performance
    db.sessions.create_index([("session_id", 1)], unique=True)
    db.sessions.create_index([("candidate_id", 1)])
    db.frame_emotions.create_index([("session_id", 1), ("timestamp", 1)])
    db.gaze_frames.create_index([("session_id", 1), ("timestamp", 1)])
    db.audio_windows.create_index([("session_id", 1), ("timestamp", 1)])
    db.lip_sync_scores.create_index([("session_id", 1), ("timestamp", 1)])
    db.fusion_results.create_index([("session_id", 1), ("timestamp", 1)])
    
    return db

def get_db():
    """Get database instance"""
    return db


