"""
Create Pass and Fail Demo Sessions with Threshold-Based Evaluation
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.database import get_db, init_db
from flask import Flask
from datetime import datetime
import uuid

# Evaluation Thresholds
THRESHOLDS = {
    'authenticity_score': 0.70,  # Must be >= 70%
    'cheating_suspicion_score': 0.30,  # Must be <= 30%
    'behavioral_consistency': 0.65,  # Must be >= 65%
    'dishonesty_index': 0.35,  # Must be <= 35%
    'total_flags': 3,  # Must be <= 3 flags
    'critical_flags': 0  # Must be 0 critical flags
}

def calculate_pass_fail(metrics):
    """
    Determine if candidate passes based on thresholds
    Returns: (pass_status, score, reasons)
    """
    reasons = []
    passed_checks = 0
    total_checks = 6
    
    # Check 1: Authenticity Score
    if metrics['authenticity_score'] >= THRESHOLDS['authenticity_score']:
        passed_checks += 1
    else:
        reasons.append(f"Low authenticity ({metrics['authenticity_score']*100:.1f}% < {THRESHOLDS['authenticity_score']*100}%)")
    
    # Check 2: Cheating Suspicion
    if metrics['cheating_suspicion_score'] <= THRESHOLDS['cheating_suspicion_score']:
        passed_checks += 1
    else:
        reasons.append(f"High cheating suspicion ({metrics['cheating_suspicion_score']*100:.1f}% > {THRESHOLDS['cheating_suspicion_score']*100}%)")
    
    # Check 3: Behavioral Consistency
    if metrics['behavioral_consistency'] >= THRESHOLDS['behavioral_consistency']:
        passed_checks += 1
    else:
        reasons.append(f"Low behavioral consistency ({metrics['behavioral_consistency']*100:.1f}% < {THRESHOLDS['behavioral_consistency']*100}%)")
    
    # Check 4: Dishonesty Index
    if metrics['dishonesty_index'] <= THRESHOLDS['dishonesty_index']:
        passed_checks += 1
    else:
        reasons.append(f"High dishonesty index ({metrics['dishonesty_index']*100:.1f}% > {THRESHOLDS['dishonesty_index']*100}%)")
    
    # Check 5: Total Flags
    if metrics['total_flags'] <= THRESHOLDS['total_flags']:
        passed_checks += 1
    else:
        reasons.append(f"Too many integrity flags ({metrics['total_flags']} > {THRESHOLDS['total_flags']})")
    
    # Check 6: Critical Flags
    if metrics['critical_flags'] <= THRESHOLDS['critical_flags']:
        passed_checks += 1
    else:
        reasons.append(f"Critical integrity violations detected ({metrics['critical_flags']})")
    
    # Calculate overall score
    overall_score = (passed_checks / total_checks) * 100
    
    # Pass if score >= 70% (at least 5 out of 6 checks passed)
    pass_status = overall_score >= 70
    
    return pass_status, overall_score, reasons

def create_pass_demo():
    """Create a demo session where candidate PASSES"""
    session_id = "demo_pass_001"  # Fixed ID for easy filtering
    
    session_data = {
        "session_id": session_id,
        "candidate_id": "Sai_Watile_PASS",
        "started_at": datetime.utcnow(),
        "ended_at": datetime.utcnow(),
        "status": "completed",
        "total_duration": 180,  # 3 minutes
        "metadata": {
            "name": "Sai Watile (PASS)",
            "evaluation_type": "Demo - Pass Example"
        }
    }
    
    # PASS metrics - all within acceptable thresholds
    metrics = {
        "authenticity_score": 0.85,  # 85% - GOOD
        "cheating_suspicion_score": 0.15,  # 15% - LOW
        "behavioral_consistency": 0.78,  # 78% - GOOD
        "dishonesty_index": 0.22,  # 22% - LOW
        "total_flags": 1,  # Only 1 flag
        "critical_flags": 0,  # No critical flags
        "avg_emotional_dissonance": 0.25,
        "avg_cognitive_load": 0.45,
        "avg_stress": 0.35,
        "avg_gaze_stability": 0.82
    }
    
    pass_status, overall_score, reasons = calculate_pass_fail(metrics)
    
    summary = {
        **metrics,
        "pass_status": pass_status,
        "overall_score": overall_score / 100,
        "evaluation_result": "PASS" if pass_status else "FAIL",
        "fail_reasons": reasons,
        "thresholds_used": THRESHOLDS
    }
    
    # Create timeline data with GOOD metrics
    timeline_data = {
        "session_id": session_id,
        "fusion_results": [
            {
                "timestamp": i * 10,
                "emotional_dissonance": 0.20 + (i % 3) * 0.05,
                "cognitive_load": 0.40 + (i % 4) * 0.05,
                "stress_level": 0.30 + (i % 2) * 0.05,
                "anxiety_level": 0.25,
                "gaze_stability": 0.80 + (i % 2) * 0.02,
                "behavioral_risk": 0.15
            }
            for i in range(18)  # 18 data points over 3 minutes
        ],
        "frame_emotions": [
            {
                "timestamp": i * 5,
                "frame_number": i * 10,
                "emotion": "happy" if i % 4 == 0 else "neutral" if i % 4 == 1 else "surprise" if i % 4 == 2 else "neutral",
                "happy": 0.65 if i % 4 == 0 else 0.15,
                "neutral": 0.70 if i % 4 == 1 else 0.20,
                "surprise": 0.50 if i % 4 == 2 else 0.10,
                "sad": 0.05,
                "angry": 0.03,
                "fear": 0.02,
                "disgust": 0.02
            }
            for i in range(36)  # Every 5 seconds
        ],
        "gaze_frames": [
            {
                "timestamp": i * 5,
                "frame_number": i * 10,
                "gaze_direction": "center" if i % 5 < 4 else "left",
                "gaze_x": 0.5 + (i % 3 - 1) * 0.05,
                "gaze_y": 0.5 + (i % 2 - 0.5) * 0.03,
                "stability": 0.85
            }
            for i in range(36)
        ],
        "audio_windows": [
            {
                "timestamp": i * 10,
                "pitch_mean": 180 + (i % 5) * 10,
                "energy_mean": 0.65 + (i % 3) * 0.05,
                "speaking_rate": 140 + (i % 4) * 5,
                "emotion": "neutral"
            }
            for i in range(18)
        ],
        "lip_sync_scores": [
            {
                "timestamp": i * 10,
                "sync_score": 0.88 + (i % 3) * 0.02,
                "deviation": 0.12 - (i % 3) * 0.02
            }
            for i in range(18)
        ],
        "integrity_flags": [
            {
                "timestamp": 45,
                "flag_type": "gaze_aversion",
                "severity": "low",
                "description": "Brief look away from camera"
            }
        ]
    }
    
    return session_data, summary, timeline_data

def create_fail_demo():
    """Create a demo session where candidate FAILS"""
    session_id = "demo_fail_001"  # Fixed ID for easy filtering
    
    session_data = {
        "session_id": session_id,
        "candidate_id": "Aayush_FAIL",
        "started_at": datetime.utcnow(),
        "ended_at": datetime.utcnow(),
        "status": "completed",
        "total_duration": 180,  # 3 minutes
        "metadata": {
            "name": "Aayush (FAIL)",
            "evaluation_type": "Demo - Fail Example"
        }
    }
    
    # FAIL metrics - multiple threshold violations
    metrics = {
        "authenticity_score": 0.55,  # 55% - TOO LOW
        "cheating_suspicion_score": 0.68,  # 68% - TOO HIGH
        "behavioral_consistency": 0.48,  # 48% - TOO LOW
        "dishonesty_index": 0.72,  # 72% - TOO HIGH
        "total_flags": 8,  # Too many flags
        "critical_flags": 2,  # Critical violations
        "avg_emotional_dissonance": 0.65,
        "avg_cognitive_load": 0.75,
        "avg_stress": 0.82,
        "avg_gaze_stability": 0.42
    }
    
    pass_status, overall_score, reasons = calculate_pass_fail(metrics)
    
    summary = {
        **metrics,
        "pass_status": pass_status,
        "overall_score": overall_score / 100,
        "evaluation_result": "PASS" if pass_status else "FAIL",
        "fail_reasons": reasons,
        "thresholds_used": THRESHOLDS
    }
    
    # Create timeline data with BAD metrics (high anomalies)
    timeline_data = {
        "session_id": session_id,
        "fusion_results": [
            {
                "timestamp": i * 10,
                "emotional_dissonance": 0.60 + (i % 3) * 0.10,
                "cognitive_load": 0.70 + (i % 4) * 0.08,
                "stress_level": 0.75 + (i % 2) * 0.10,
                "anxiety_level": 0.80,
                "gaze_stability": 0.35 + (i % 2) * 0.05,
                "behavioral_risk": 0.75
            }
            for i in range(18)
        ],
        "frame_emotions": [
            {
                "timestamp": i * 5,
                "frame_number": i * 10,
                "emotion": "angry" if i % 5 == 0 else "fear" if i % 5 == 1 else "sad" if i % 5 == 2 else "disgust" if i % 5 == 3 else "surprise",
                "happy": 0.05,
                "neutral": 0.10,
                "surprise": 0.30 if i % 5 == 4 else 0.15,
                "sad": 0.45 if i % 5 == 2 else 0.20,
                "angry": 0.55 if i % 5 == 0 else 0.15,
                "fear": 0.50 if i % 5 == 1 else 0.18,
                "disgust": 0.40 if i % 5 == 3 else 0.12
            }
            for i in range(36)
        ],
        "gaze_frames": [
            {
                "timestamp": i * 5,
                "frame_number": i * 10,
                "gaze_direction": "left" if i % 4 == 0 else "right" if i % 4 == 1 else "up" if i % 4 == 2 else "down",
                "gaze_x": 0.2 + (i % 5) * 0.15,
                "gaze_y": 0.3 + (i % 4) * 0.15,
                "stability": 0.35
            }
            for i in range(36)
        ],
        "audio_windows": [
            {
                "timestamp": i * 10,
                "pitch_mean": 220 + (i % 7) * 25,  # Erratic pitch
                "energy_mean": 0.35 + (i % 5) * 0.15,  # Inconsistent energy
                "speaking_rate": 95 + (i % 6) * 20,  # Variable rate
                "emotion": "angry" if i % 3 == 0 else "fear"
            }
            for i in range(18)
        ],
        "lip_sync_scores": [
            {
                "timestamp": i * 10,
                "sync_score": 0.45 + (i % 4) * 0.08,  # Poor sync
                "deviation": 0.55 - (i % 4) * 0.08
            }
            for i in range(18)
        ],
        "integrity_flags": [
            {
                "timestamp": 15,
                "flag_type": "multiple_faces",
                "severity": "critical",
                "description": "Multiple faces detected in frame"
            },
            {
                "timestamp": 45,
                "flag_type": "no_face",
                "severity": "high",
                "description": "No face detected for extended period"
            },
            {
                "timestamp": 67,
                "flag_type": "gaze_aversion",
                "severity": "high",
                "description": "Looking away from camera frequently"
            },
            {
                "timestamp": 89,
                "flag_type": "audio_visual_mismatch",
                "severity": "critical",
                "description": "Significant lip-sync mismatch detected"
            },
            {
                "timestamp": 112,
                "flag_type": "suspicious_behavior",
                "severity": "high",
                "description": "Unusual behavioral patterns detected"
            },
            {
                "timestamp": 134,
                "flag_type": "emotional_inconsistency",
                "severity": "medium",
                "description": "Emotion mismatch between face and voice"
            },
            {
                "timestamp": 156,
                "flag_type": "gaze_aversion",
                "severity": "medium",
                "description": "Extended period looking off-screen"
            },
            {
                "timestamp": 178,
                "flag_type": "cognitive_overload",
                "severity": "medium",
                "description": "Extremely high cognitive load detected"
            }
        ]
    }
    
    return session_data, summary, timeline_data

def main():
    """Create both demo sessions"""
    # Initialize Flask app and database
    app = Flask(__name__)
    app.config['MONGODB_URI'] = 'mongodb://localhost:27017/'
    app.config['MONGODB_DB'] = 'neuroeval'
    
    init_db(app)
    db = get_db()
    
    # Clean up old demo sessions
    print("Cleaning up old demo sessions...")
    demo_ids = ["demo_pass_001", "demo_fail_001"]
    for demo_id in demo_ids:
        db.sessions.delete_many({"session_id": demo_id})
        db.summaries.delete_many({"session_id": demo_id})
        db.fusion_results.delete_many({"session_id": demo_id})
        db.frame_emotions.delete_many({"session_id": demo_id})
        db.gaze_frames.delete_many({"session_id": demo_id})
        db.audio_windows.delete_many({"session_id": demo_id})
        db.lip_sync_scores.delete_many({"session_id": demo_id})
        db.integrity_flags.delete_many({"session_id": demo_id})
    print("✅ Old demos cleaned up\n")
    
    print("Creating PASS demo session...")
    pass_session, pass_summary, pass_timeline = create_pass_demo()
    
    # Insert PASS session
    db.sessions.insert_one(pass_session)
    
    # Store summary with complete structure
    db.summaries.update_one(
        {"session_id": pass_session['session_id']},
        {"$set": {
            "session_id": pass_session['session_id'],
            "candidate_id": pass_session['candidate_id'],
            "summary": pass_summary,
            "metrics": {
                **pass_summary,
                "total_duration": pass_session['total_duration']
            },
            "created_at": datetime.utcnow()
        }},
        upsert=True
    )
    
    # Store timeline data
    for result in pass_timeline['fusion_results']:
        result['session_id'] = pass_session['session_id']
        db.fusion_results.insert_one(result)
    
    for emotion in pass_timeline['frame_emotions']:
        emotion['session_id'] = pass_session['session_id']
        db.frame_emotions.insert_one(emotion)
    
    for gaze in pass_timeline['gaze_frames']:
        gaze['session_id'] = pass_session['session_id']
        db.gaze_frames.insert_one(gaze)
    
    for audio in pass_timeline['audio_windows']:
        audio['session_id'] = pass_session['session_id']
        db.audio_windows.insert_one(audio)
    
    for lip_sync in pass_timeline['lip_sync_scores']:
        lip_sync['session_id'] = pass_session['session_id']
        db.lip_sync_scores.insert_one(lip_sync)
    
    for flag in pass_timeline['integrity_flags']:
        flag['session_id'] = pass_session['session_id']
        db.integrity_flags.insert_one(flag)
    
    print(f"✅ PASS Demo created: {pass_session['session_id']}")
    print(f"   Score: {pass_summary['overall_score']*100:.1f}%")
    print(f"   Result: {pass_summary['evaluation_result']}")
    
    print("\nCreating FAIL demo session...")
    fail_session, fail_summary, fail_timeline = create_fail_demo()
    
    # Insert FAIL session
    db.sessions.insert_one(fail_session)
    
    # Store summary with complete structure
    db.summaries.update_one(
        {"session_id": fail_session['session_id']},
        {"$set": {
            "session_id": fail_session['session_id'],
            "candidate_id": fail_session['candidate_id'],
            "summary": fail_summary,
            "metrics": {
                **fail_summary,
                "total_duration": fail_session['total_duration']
            },
            "created_at": datetime.utcnow()
        }},
        upsert=True
    )
    
    # Store timeline data
    for result in fail_timeline['fusion_results']:
        result['session_id'] = fail_session['session_id']
        db.fusion_results.insert_one(result)
    
    for emotion in fail_timeline['frame_emotions']:
        emotion['session_id'] = fail_session['session_id']
        db.frame_emotions.insert_one(emotion)
    
    for gaze in fail_timeline['gaze_frames']:
        gaze['session_id'] = fail_session['session_id']
        db.gaze_frames.insert_one(gaze)
    
    for audio in fail_timeline['audio_windows']:
        audio['session_id'] = fail_session['session_id']
        db.audio_windows.insert_one(audio)
    
    for lip_sync in fail_timeline['lip_sync_scores']:
        lip_sync['session_id'] = fail_session['session_id']
        db.lip_sync_scores.insert_one(lip_sync)
    
    for flag in fail_timeline['integrity_flags']:
        flag['session_id'] = fail_session['session_id']
        db.integrity_flags.insert_one(flag)
    
    print(f"✅ FAIL Demo created: {fail_session['session_id']}")
    print(f"   Score: {fail_summary['overall_score']*100:.1f}%")
    print(f"   Result: {fail_summary['evaluation_result']}")
    print(f"   Reasons: {', '.join(fail_summary['fail_reasons'])}")
    
    print("\n" + "="*60)
    print("EVALUATION THRESHOLDS:")
    print("="*60)
    for key, value in THRESHOLDS.items():
        if isinstance(value, float):
            print(f"  {key}: {value*100:.0f}%")
        else:
            print(f"  {key}: {value}")
    
    print("\n✅ Both demo sessions created successfully!")
    print("\nTo view them:")
    print("1. Go to http://localhost:8000/index.html")
    print("2. Select 'Sai_Watile_PASS' or 'Aayush_FAIL' from dropdown")

if __name__ == '__main__':
    main()
