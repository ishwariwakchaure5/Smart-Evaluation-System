"""
MongoDB collection schemas for NeuroEval
"""

from datetime import datetime
from typing import List, Dict, Optional

# Schema definitions (for documentation and validation)

CANDIDATE_SCHEMA = {
    "candidate_id": str,  # Unique identifier
    "name": str,
    "email": str,
    "created_at": datetime,
    "metadata": dict  # Additional candidate info
}

SESSION_SCHEMA = {
    "session_id": str,  # Unique identifier
    "candidate_id": str,
    "started_at": datetime,
    "ended_at": Optional[datetime],
    "status": str,  # "active", "completed", "aborted"
    "total_duration": float,  # seconds
    "chunks_received": int,
    "video_path": Optional[str],
    "audio_path": Optional[str],
    "metadata": dict
}

FRAME_EMOTION_SCHEMA = {
    "session_id": str,
    "frame_number": int,
    "timestamp": float,  # seconds from session start
    "emotion_vector": Dict[str, float],  # {"angry": 0.1, "happy": 0.8, ...}
    "dominant_emotion": str,
    "confidence": float,
    "face_detected": bool,
    "face_count": int,
    "bbox": Optional[List[float]]  # [x, y, width, height]
}

GAZE_FRAME_SCHEMA = {
    "session_id": str,
    "frame_number": int,
    "timestamp": float,
    "gaze_class": str,  # "center", "left", "right", "up", "down", "offscreen"
    "gaze_confidence": float,
    "head_pose": Dict[str, float],  # {"pitch": 0.1, "yaw": -0.2, "roll": 0.05}
    "landmarks": Optional[List[List[float]]],  # Face mesh landmarks
    "face_detected": bool
}

AUDIO_WINDOW_SCHEMA = {
    "session_id": str,
    "window_id": str,
    "timestamp": float,  # start time of window
    "duration": float,  # window duration in seconds
    "emotion_vector": Dict[str, float],  # audio emotion prediction
    "prosody_features": {
        "mfcc": List[float],  # MFCC coefficients (13-20 features)
        "zcr": float,  # Zero Crossing Rate
        "rms": float,  # Root Mean Square energy
        "spectral_centroid": float,
        "spectral_rolloff": float,
        "pitch": float
    },
    "audio_quality": float,  # 0-1 score
    "speech_detected": bool
}

LIP_SYNC_SCORE_SCHEMA = {
    "session_id": str,
    "window_id": str,
    "timestamp": float,
    "duration": float,
    "sync_deviation": float,  # DTW distance
    "phoneme_timings": List[Dict[str, float]],  # [{"phoneme": "ah", "time": 0.5}, ...]
    "lip_landmarks": List[List[float]],  # Lip region landmarks
    "authenticity_score": float,  # 0-1 (1 = authentic)
    "playback_probability": float,  # 0-1 (probability of playback/deepfake)
    "sync_quality": str  # "good", "moderate", "poor"
}

FUSION_RESULT_SCHEMA = {
    "session_id": str,
    "timestamp": float,
    "window_duration": float,
    "emotional_dissonance": float,  # Euclidean distance between face/audio emotions
    "cognitive_load": float,  # 0-1 estimated cognitive load
    "stress_level": float,  # 0-1 stress indicator
    "anxiety_level": float,  # 0-1 anxiety indicator
    "gaze_stability": float,  # 0-1 (1 = stable gaze)
    "behavioral_risk": float,  # 0-1 composite risk score
    "face_emotion": Dict[str, float],
    "audio_emotion": Dict[str, float],
    "gaze_pattern": str,
    "lip_sync_score": Optional[float]
}

INTEGRITY_FLAG_SCHEMA = {
    "session_id": str,
    "timestamp": float,
    "flag_type": str,  # "multiple_faces", "face_absent", "gaze_off", "audio_mismatch", "lip_sync_anomaly"
    "severity": str,  # "low", "medium", "high", "critical"
    "description": str,
    "metadata": dict
}

HR_INSIGHT_SCHEMA = {
    "session_id": str,
    "candidate_id": str,
    "generated_at": datetime,
    "summary": {
        "authenticity_score": float,  # 0-1 overall authenticity
        "cheating_suspicion_score": float,  # 0-1 suspicion level
        "behavioral_risk_index": float,  # 0-1 composite risk
        "stress_variance": float,
        "total_flags": int,
        "critical_flags": int
    },
    "timeline": {
        "emotional_dissonance": List[Dict[str, float]],  # [{"time": 0.5, "value": 0.3}, ...]
        "gaze_stability": List[Dict[str, float]],
        "cognitive_load": List[Dict[str, float]],
        "lip_sync_deviation": List[Dict[str, float]],
        "stress_curve": List[Dict[str, float]]
    },
    "anomalies": List[Dict],  # Peak detection results
    "metrics": {
        "avg_emotional_dissonance": float,
        "avg_cognitive_load": float,
        "avg_stress": float,
        "gaze_off_percentage": float,
        "face_absent_percentage": float
    }
}


