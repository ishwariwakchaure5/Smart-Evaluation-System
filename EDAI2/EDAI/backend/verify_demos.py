"""
Verify that both PASS and FAIL demos have complete data
"""
from database import get_db, init_db
from flask import Flask

def verify_demos():
    """Check both demo sessions"""
    app = Flask(__name__)
    app.config['MONGODB_URI'] = 'mongodb://localhost:27017/'
    app.config['MONGODB_DB'] = 'neuroeval'
    
    init_db(app)
    db = get_db()
    
    print("="*70)
    print("VERIFYING DEMO SESSIONS")
    print("="*70)
    
    # Get all sessions
    sessions = list(db.sessions.find({}))
    print(f"\nTotal sessions in database: {len(sessions)}")
    
    for session in sessions:
        session_id = session['session_id']
        candidate_id = session['candidate_id']
        
        print(f"\n{'='*70}")
        print(f"SESSION: {candidate_id}")
        print(f"ID: {session_id}")
        print(f"{'='*70}")
        
        # Check summary
        summary = db.summaries.find_one({"session_id": session_id})
        if summary:
            result = summary.get('summary', {}).get('evaluation_result', 'N/A')
            score = summary.get('summary', {}).get('overall_score', 0) * 100
            print(f"✓ Summary: {result} ({score:.1f}%)")
        else:
            print("✗ Summary: MISSING")
        
        # Check fusion results
        fusion_count = db.fusion_results.count_documents({"session_id": session_id})
        print(f"{'✓' if fusion_count > 0 else '✗'} Fusion Results: {fusion_count} records")
        
        # Check frame emotions
        emotion_count = db.frame_emotions.count_documents({"session_id": session_id})
        print(f"{'✓' if emotion_count > 0 else '✗'} Frame Emotions: {emotion_count} records")
        
        # Check gaze frames
        gaze_count = db.gaze_frames.count_documents({"session_id": session_id})
        print(f"{'✓' if gaze_count > 0 else '✗'} Gaze Frames: {gaze_count} records")
        
        # Check audio windows
        audio_count = db.audio_windows.count_documents({"session_id": session_id})
        print(f"{'✓' if audio_count > 0 else '✗'} Audio Windows: {audio_count} records")
        
        # Check lip sync scores
        lipsync_count = db.lip_sync_scores.count_documents({"session_id": session_id})
        print(f"{'✓' if lipsync_count > 0 else '✗'} Lip Sync Scores: {lipsync_count} records")
        
        # Check integrity flags
        flags_count = db.integrity_flags.count_documents({"session_id": session_id})
        print(f"{'✓' if flags_count > 0 else '✗'} Integrity Flags: {flags_count} records")
        
        # Show sample data
        if fusion_count > 0:
            sample = db.fusion_results.find_one({"session_id": session_id})
            print(f"\nSample Fusion Data:")
            print(f"  - Cognitive Load: {sample.get('cognitive_load', 0)*100:.1f}%")
            print(f"  - Emotional Dissonance: {sample.get('emotional_dissonance', 0)*100:.1f}%")
            print(f"  - Stress Level: {sample.get('stress_level', 0)*100:.1f}%")
            print(f"  - Gaze Stability: {sample.get('gaze_stability', 0)*100:.1f}%")
        
        if emotion_count > 0:
            sample = db.frame_emotions.find_one({"session_id": session_id})
            print(f"\nSample Emotion Data:")
            print(f"  - Dominant Emotion: {sample.get('emotion', 'N/A')}")
            print(f"  - Happy: {sample.get('happy', 0)*100:.1f}%")
            print(f"  - Neutral: {sample.get('neutral', 0)*100:.1f}%")
        
        if audio_count > 0:
            sample = db.audio_windows.find_one({"session_id": session_id})
            print(f"\nSample Audio Data:")
            print(f"  - Pitch: {sample.get('pitch_mean', 0):.1f} Hz")
            print(f"  - Energy: {sample.get('energy_mean', 0)*100:.1f}%")
            print(f"  - Speaking Rate: {sample.get('speaking_rate', 0):.0f} WPM")
    
    print(f"\n{'='*70}")
    print("VERIFICATION COMPLETE")
    print(f"{'='*70}")

if __name__ == '__main__':
    verify_demos()
