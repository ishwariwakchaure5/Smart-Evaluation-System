"""
Generate sample analysis data for testing dashboard
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from pymongo import MongoClient
from datetime import datetime
import numpy as np

# Connect to MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['neuroeval']

def generate_sample_data(session_id):
    """Generate sample analysis data for a session"""
    
    # Check if session exists
    session = db.sessions.find_one({"session_id": session_id})
    if not session:
        print(f"Session {session_id} not found!")
        return False
    
    print(f"Generating sample data for session: {session_id}")
    
    # Generate frame emotions (30 seconds at 2 fps = 60 frames)
    frame_emotions = []
    for i in range(60):
        timestamp = i * 0.5
        emotion_vector = {
            "happy": np.random.uniform(0.1, 0.8),
            "sad": np.random.uniform(0.05, 0.3),
            "angry": np.random.uniform(0.05, 0.2),
            "neutral": np.random.uniform(0.2, 0.6),
            "fear": np.random.uniform(0.05, 0.2),
            "surprise": np.random.uniform(0.05, 0.3)
        }
        # Normalize
        total = sum(emotion_vector.values())
        emotion_vector = {k: v/total for k, v in emotion_vector.items()}
        
        frame_emotions.append({
            "session_id": session_id,
            "frame_number": i,
            "timestamp": timestamp,
            "emotion_vector": emotion_vector,
            "dominant_emotion": max(emotion_vector, key=emotion_vector.get),
            "confidence": max(emotion_vector.values()),
            "face_detected": True,
            "face_count": 1
        })
    
    # Clear existing and insert
    db.frame_emotions.delete_many({"session_id": session_id})
    db.frame_emotions.insert_many(frame_emotions)
    print(f"✓ Generated {len(frame_emotions)} frame emotions")
    
    # Generate gaze data
    gaze_frames = []
    gaze_classes = ['center', 'left', 'right', 'up', 'down']
    for i in range(60):
        timestamp = i * 0.5
        gaze_frames.append({
            "session_id": session_id,
            "frame_number": i,
            "timestamp": timestamp,
            "gaze_class": np.random.choice(gaze_classes, p=[0.6, 0.1, 0.1, 0.1, 0.1]),
            "gaze_confidence": np.random.uniform(0.7, 0.95),
            "head_pose": {
                "pitch": np.random.uniform(-10, 10),
                "yaw": np.random.uniform(-15, 15),
                "roll": np.random.uniform(-5, 5)
            },
            "face_detected": True
        })
    
    db.gaze_frames.delete_many({"session_id": session_id})
    db.gaze_frames.insert_many(gaze_frames)
    print(f"✓ Generated {len(gaze_frames)} gaze frames")
    
    # Generate audio windows (30 seconds / 3 second windows = 10 windows)
    audio_windows = []
    for i in range(10):
        timestamp = i * 3.0
        emotion_vector = {
            "happy": np.random.uniform(0.1, 0.7),
            "sad": np.random.uniform(0.1, 0.4),
            "angry": np.random.uniform(0.05, 0.3),
            "neutral": np.random.uniform(0.2, 0.5)
        }
        total = sum(emotion_vector.values())
        emotion_vector = {k: v/total for k, v in emotion_vector.items()}
        
        audio_windows.append({
            "session_id": session_id,
            "window_id": f"{session_id}_audio_{timestamp}",
            "timestamp": timestamp,
            "duration": 3.0,
            "emotion_vector": emotion_vector,
            "prosody_features": {
                "mfcc": [float(np.random.uniform(-10, 10)) for _ in range(13)],
                "zcr": float(np.random.uniform(0.05, 0.15)),
                "rms": float(np.random.uniform(0.1, 0.4)),
                "spectral_centroid": float(np.random.uniform(1000, 3000)),
                "spectral_rolloff": float(np.random.uniform(2000, 5000)),
                "pitch": float(np.random.uniform(100, 250))
            },
            "audio_quality": float(np.random.uniform(0.7, 0.95)),
            "speech_detected": True
        })
    
    db.audio_windows.delete_many({"session_id": session_id})
    db.audio_windows.insert_many(audio_windows)
    print(f"✓ Generated {len(audio_windows)} audio windows")
    
    # Generate fusion results (every 5 seconds = 6 windows)
    fusion_results = []
    for i in range(6):
        timestamp = i * 5.0
        fusion_results.append({
            "session_id": session_id,
            "timestamp": timestamp,
            "emotional_dissonance": float(np.random.uniform(0.1, 0.6)),
            "cognitive_load": float(np.random.uniform(0.3, 0.8)),
            "stress_level": float(np.random.uniform(0.2, 0.7)),
            "anxiety_level": float(np.random.uniform(0.1, 0.5)),
            "gaze_stability": float(np.random.uniform(0.6, 0.95)),
            "behavioral_risk": float(np.random.uniform(0.1, 0.4))
        })
    
    db.fusion_results.delete_many({"session_id": session_id})
    db.fusion_results.insert_many(fusion_results)
    print(f"✓ Generated {len(fusion_results)} fusion results")
    
    # Generate lip sync data
    lip_sync_data = {
        "session_id": session_id,
        "window_id": f"{session_id}_lipsync",
        "timestamp": 0,
        "duration": 30.0,
        "sync_deviation": float(np.random.uniform(0.1, 0.3)),
        "authenticity_score": float(np.random.uniform(0.7, 0.95)),
        "playback_probability": float(np.random.uniform(0.05, 0.2)),
        "sync_quality": "good"
    }
    
    db.lip_sync_scores.delete_many({"session_id": session_id})
    db.lip_sync_scores.insert_one(lip_sync_data)
    print(f"✓ Generated lip sync data")
    
    # Generate HR insights
    hr_insight = {
        "session_id": session_id,
        "candidate_id": session.get("candidate_id"),
        "generated_at": datetime.utcnow(),
        "summary": {
            "authenticity_score": float(np.random.uniform(0.75, 0.95)),
            "cheating_suspicion_score": float(np.random.uniform(0.05, 0.25)),
            "behavioral_risk_index": float(np.random.uniform(0.1, 0.4)),
            "stress_variance": float(np.random.uniform(0.05, 0.2)),
            "total_flags": 2,
            "critical_flags": 0
        },
        "timeline": {
            "emotional_dissonance": [{"time": r["timestamp"], "value": r["emotional_dissonance"]} for r in fusion_results],
            "gaze_stability": [{"time": r["timestamp"], "value": r["gaze_stability"]} for r in fusion_results],
            "cognitive_load": [{"time": r["timestamp"], "value": r["cognitive_load"]} for r in fusion_results],
            "lip_sync_deviation": [{"time": 0, "value": lip_sync_data["sync_deviation"]}],
            "stress_curve": [{"time": r["timestamp"], "value": r["stress_level"]} for r in fusion_results]
        },
        "anomalies": [],
        "metrics": {
            "avg_emotional_dissonance": float(np.mean([r["emotional_dissonance"] for r in fusion_results])),
            "avg_cognitive_load": float(np.mean([r["cognitive_load"] for r in fusion_results])),
            "avg_stress": float(np.mean([r["stress_level"] for r in fusion_results])),
            "gaze_off_percentage": float(np.random.uniform(0.1, 0.3)),
            "face_absent_percentage": float(np.random.uniform(0.0, 0.1))
        }
    }
    
    db.hr_insights.delete_many({"session_id": session_id})
    db.hr_insights.insert_one(hr_insight)
    print(f"✓ Generated HR insights")
    
    print(f"\n✅ Sample data generated successfully for session: {session_id}")
    print(f"You can now view this session in the dashboard!")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_sample_data.py <session_id>")
        print("\nAvailable sessions:")
        sessions = list(db.sessions.find().sort("started_at", -1).limit(5))
        for s in sessions:
            print(f"  - {s['session_id']} ({s.get('status', 'unknown')})")
        sys.exit(1)
    
    session_id = sys.argv[1]
    generate_sample_data(session_id)
