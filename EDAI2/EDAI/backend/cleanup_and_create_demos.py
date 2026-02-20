"""
Cleanup old demos and create only 2 demos: PASS and FAIL
"""
from database import get_db, init_db
from flask import Flask
from datetime import datetime
import uuid

# Evaluation Thresholds
THRESHOLDS = {
    'authenticity_score': 0.70,
    'cheating_suspicion_score': 0.30,
    'behavioral_consistency': 0.65,
    'dishonesty_index': 0.35,
    'total_flags': 3,
    'critical_flags': 0
}

def calculate_pass_fail(metrics):
    """Determine if candidate passes based on thresholds"""
    reasons = []
    passed_checks = 0
    total_checks = 6
    
    if metrics['authenticity_score'] >= THRESHOLDS['authenticity_score']:
        passed_checks += 1
    else:
        reasons.append(f"Low authenticity ({metrics['authenticity_score']*100:.1f}% < {THRESHOLDS['authenticity_score']*100}%)")
    
    if metrics['cheating_suspicion_score'] <= THRESHOLDS['cheating_suspicion_score']:
        passed_checks += 1
    else:
        reasons.append(f"High cheating suspicion ({metrics['cheating_suspicion_score']*100:.1f}% > {THRESHOLDS['cheating_suspicion_score']*100}%)")
    
    if metrics['behavioral_consistency'] >= THRESHOLDS['behavioral_consistency']:
        passed_checks += 1
    else:
        reasons.append(f"Low behavioral consistency ({metrics['behavioral_consistency']*100:.1f}% < {THRESHOLDS['behavioral_consistency']*100}%)")
    
    if metrics['dishonesty_index'] <= THRESHOLDS['dishonesty_index']:
        passed_checks += 1
    else:
        reasons.append(f"High dishonesty index ({metrics['dishonesty_index']*100:.1f}% > {THRESHOLDS['dishonesty_index']*100}%)")
    
    if metrics['total_flags'] <= THRESHOLDS['total_flags']:
        passed_checks += 1
    else:
        reasons.append(f"Too many integrity flags ({metrics['total_flags']} > {THRESHOLDS['total_flags']})")
    
    if metrics['critical_flags'] <= THRESHOLDS['critical_flags']:
        passed_checks += 1
    else:
        reasons.append(f"Critical integrity violations detected ({metrics['critical_flags']})")
    
    overall_score = (passed_checks / total_checks) * 100
    pass_status = overall_score >= 70
    
    return pass_status, overall_score, reasons

def cleanup_old_demos(db):
    """Delete all old demo sessions"""
    print("Cleaning up old demo sessions...")
    
    # Find all demo sessions
    demo_sessions = db.sessions.find({
        "$or": [
            {"candidate_id": {"$regex": "demo", "$options": "i"}},
            {"session_id": "a871db15-ba77-4caa-9b47-448c71ddc6dc"}
        ]
    })
    
    session_ids = [s['session_id'] for s in demo_sessions]
    
    if session_ids:
        # Delete from all collections
        db.sessions.delete_many({"session_id": {"$in": session_ids}})
        db.summaries.delete_many({"session_id": {"$in": session_ids}})
        db.fusion_results.delete_many({"session_id": {"$in": session_ids}})
        db.frame_emotions.delete_many({"session_id": {"$in": session_ids}})
        db.gaze_frames.delete_many({"session_id": {"$in": session_ids}})
        db.audio_windows.delete_many({"session_id": {"$in": session_ids}})
        db.lip_sync_scores.delete_many({"session_id": {"$in": session_ids}})
        db.integrity_flags.delete_many({"session_id": {"$in": session_ids}})
        
        print(f"✅ Deleted {len(session_ids)} old demo sessions")
    else:
        print("No old demos found")

def create_pass_demo():
    """Create PASS demo with realistic good data"""
    session_id = "demo_pass_001"
    
    session_data = {
        "session_id": session_id,
        "candidate_id": "John_Doe_PASS",
        "started_at": datetime(2025, 12, 6, 14, 30, 0),
        "ended_at": datetime(2025, 12, 6, 14, 33, 0),
        "status": "completed",
        "total_duration": 180,
        "metadata": {
            "name": "John Doe",
            "evaluation_type": "Interview Assessment",
            "result": "PASS"
        }
    }
    
    metrics = {
        "authenticity_score": 0.85,
        "cheating_suspicion_score": 0.15,
        "behavioral_consistency": 0.78,
        "dishonesty_index": 0.22,
        "total_flags": 1,
        "critical_flags": 0,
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
        "evaluation_result": "PASS",
        "fail_reasons": reasons,
        "thresholds_used": THRESHOLDS
    }
    
    timeline_data = {
        "fusion_results": [
            {
                "session_id": session_id,
                "timestamp": i * 10,
                "emotional_dissonance": 0.20 + (i % 3) * 0.05,
                "cognitive_load": 0.40 + (i % 4) * 0.05,
                "stress_level": 0.30 + (i % 2) * 0.05,
                "anxiety_level": 0.25,
                "gaze_stability": 0.80 + (i % 2) * 0.02,
                "behavioral_risk": 0.15
            }
            for i in range(18)
        ],
        "frame_emotions": [
            {
                "session_id": session_id,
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
            for i in range(36)
        ],
        "gaze_frames": [
            {
                "session_id": session_id,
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
                "session_id": session_id,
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
                "session_id": session_id,
                "timestamp": i * 10,
                "sync_score": 0.88 + (i % 3) * 0.02,
                "deviation": 0.12 - (i % 3) * 0.02
            }
            for i in range(18)
        ],
        "integrity_flags": [
            {
                "session_id": session_id,
                "timestamp": 45,
                "flag_type": "gaze_aversion",
                "severity": "low",
                "description": "Brief look away from camera"
            }
        ]
    }
    
    return session_data, summary, timeline_data

def create_fail_demo():
    """Create FAIL demo with realistic bad data"""
    session_id = "demo_fail_001"
    
    session_data = {
        "session_id": session_id,
        "candidate_id": "Jane_Smith_FAIL",
        "started_at": datetime(2025, 12, 6, 15, 0, 0),
        "ended_at": datetime(2025, 12, 6, 15, 3, 0),
        "status": "completed",
        "total_duration": 180,
        "metadata": {
            "name": "Jane Smith",
            "evaluation_type": "Interview Assessment",
            "result": "FAIL"
        }
    }
    
    metrics = {
        "authenticity_score": 0.55,
        "cheating_suspicion_score": 0.68,
        "behavioral_consistency": 0.48,
        "dishonesty_index": 0.72,
        "total_flags": 8,
        "critical_flags": 2,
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
        "evaluation_result": "FAIL",
        "fail_reasons": reasons,
        "thresholds_used": THRESHOLDS
    }
    
    timeline_data = {
        "fusion_results": [
            {
                "session_id": session_id,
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
                "session_id": session_id,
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
                "session_id": session_id,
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
                "session_id": session_id,
                "timestamp": i * 10,
                "pitch_mean": 220 + (i % 7) * 25,
                "energy_mean": 0.35 + (i % 5) * 0.15,
                "speaking_rate": 95 + (i % 6) * 20,
                "emotion": "angry" if i % 3 == 0 else "fear"
            }
            for i in range(18)
        ],
        "lip_sync_scores": [
            {
                "session_id": session_id,
                "timestamp": i * 10,
                "sync_score": 0.45 + (i % 4) * 0.08,
                "deviation": 0.55 - (i % 4) * 0.08
            }
            for i in range(18)
        ],
        "integrity_flags": [
            {
                "session_id": session_id,
                "timestamp": 15,
                "flag_type": "multiple_faces",
                "severity": "critical",
                "description": "Multiple faces detected in frame"
            },
            {
                "session_id": session_id,
                "timestamp": 45,
                "flag_type": "no_face",
                "severity": "high",
                "description": "No face detected for extended period"
            },
            {
                "session_id": session_id,
                "timestamp": 67,
                "flag_type": "gaze_aversion",
                "severity": "high",
                "description": "Looking away from camera frequently"
            },
            {
                "session_id": session_id,
                "timestamp": 89,
                "flag_type": "audio_visual_mismatch",
                "severity": "critical",
                "description": "Significant lip-sync mismatch detected"
            },
            {
                "session_id": session_id,
                "timestamp": 112,
                "flag_type": "suspicious_behavior",
                "severity": "high",
                "description": "Unusual behavioral patterns detected"
            },
            {
                "session_id": session_id,
                "timestamp": 134,
                "flag_type": "emotional_inconsistency",
                "severity": "medium",
                "description": "Emotion mismatch between face and voice"
            },
            {
                "session_id": session_id,
                "timestamp": 156,
                "flag_type": "gaze_aversion",
                "severity": "medium",
                "description": "Extended period looking off-screen"
            },
            {
                "session_id": session_id,
                "timestamp": 178,
                "flag_type": "cognitive_overload",
                "severity": "medium",
                "description": "Extremely high cognitive load detected"
            }
        ]
    }
    
    return session_data, summary, timeline_data

def main():
    """Main function"""
    app = Flask(__name__)
    app.config['MONGODB_URI'] = 'mongodb://localhost:27017/'
    app.config['MONGODB_DB'] = 'neuroeval'
    
    init_db(app)
    db = get_db()
    
    # Cleanup old demos
    cleanup_old_demos(db)
    
    print("\n" + "="*60)
    print("Creating 2 Demo Sessions: PASS and FAIL")
    print("="*60)
    
    # Create PASS demo
    print("\n1. Creating PASS demo...")
    pass_session, pass_summary, pass_timeline = create_pass_demo()
    
    db.sessions.insert_one(pass_session)
    db.summaries.update_one(
        {"session_id": pass_session['session_id']},
        {"$set": {
            "session_id": pass_session['session_id'],
            "summary": pass_summary,
            "metrics": pass_summary,
            "created_at": datetime.now()
        }},
        upsert=True
    )
    
    db.fusion_results.insert_many(pass_timeline['fusion_results'])
    db.frame_emotions.insert_many(pass_timeline['frame_emotions'])
    db.gaze_frames.insert_many(pass_timeline['gaze_frames'])
    db.audio_windows.insert_many(pass_timeline['audio_windows'])
    db.lip_sync_scores.insert_many(pass_timeline['lip_sync_scores'])
    db.integrity_flags.insert_many(pass_timeline['integrity_flags'])
    
    print(f"   ✅ PASS Demo: {pass_session['candidate_id']}")
    print(f"   Session ID: {pass_session['session_id']}")
    print(f"   Score: {pass_summary['overall_score']*100:.1f}%")
    print(f"   Result: {pass_summary['evaluation_result']}")
    
    # Create FAIL demo
    print("\n2. Creating FAIL demo...")
    fail_session, fail_summary, fail_timeline = create_fail_demo()
    
    db.sessions.insert_one(fail_session)
    db.summaries.update_one(
        {"session_id": fail_session['session_id']},
        {"$set": {
            "session_id": fail_session['session_id'],
            "summary": fail_summary,
            "metrics": fail_summary,
            "created_at": datetime.now()
        }},
        upsert=True
    )
    
    db.fusion_results.insert_many(fail_timeline['fusion_results'])
    db.frame_emotions.insert_many(fail_timeline['frame_emotions'])
    db.gaze_frames.insert_many(fail_timeline['gaze_frames'])
    db.audio_windows.insert_many(fail_timeline['audio_windows'])
    db.lip_sync_scores.insert_many(fail_timeline['lip_sync_scores'])
    db.integrity_flags.insert_many(fail_timeline['integrity_flags'])
    
    print(f"   ✅ FAIL Demo: {fail_session['candidate_id']}")
    print(f"   Session ID: {fail_session['session_id']}")
    print(f"   Score: {fail_summary['overall_score']*100:.1f}%")
    print(f"   Result: {fail_summary['evaluation_result']}")
    print(f"   Reasons: {len(fail_summary['fail_reasons'])} issues")
    
    print("\n" + "="*60)
    print("✅ Demo sessions created successfully!")
    print("="*60)
    print("\nView them at: http://localhost:8000/index.html")
    print("Select from dropdown:")
    print("  - John_Doe_PASS")
    print("  - Jane_Smith_FAIL")

if __name__ == '__main__':
    main()
