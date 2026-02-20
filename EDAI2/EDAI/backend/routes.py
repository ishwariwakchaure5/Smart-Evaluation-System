"""
Flask API routes for NeuroEval
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import os
import uuid
import logging
import numpy as np
from database import get_db
from utils.video_processor import VideoProcessor
from concurrent.futures import ThreadPoolExecutor
from config import Config

logger = logging.getLogger(__name__)

# Lazy import ML modules (optional - may not be available)
try:
    from ml.emotion_detector import EmotionDetector
    from ml.audio_analyzer import AudioAnalyzer
    from ml.gaze_tracker import GazeTracker
    from ml.fusion_engine import BehavioralFusionEngine
    from ml.lip_sync_analyzer import LipSyncAnalyzer
    from ml.anomaly_detector import AnomalyDetector
    from ml.behavioral_consistency import BehavioralConsistencyAnalyzer
    from ml.micro_expression_detector import MicroExpressionDetector
    from ml.text_deception_detector import TextDeceptionDetector
    ML_AVAILABLE = True
except ImportError as e:
    logger.warning(f"ML modules not available: {e}. Core API will work but ML features disabled.")
    ML_AVAILABLE = False
    # Create dummy classes
    class EmotionDetector:
        def __init__(self, *args, **kwargs): pass
        def detect_emotions(self, *args, **kwargs): return {}
    class AudioAnalyzer:
        def __init__(self, *args, **kwargs): pass
    class GazeTracker:
        def __init__(self, *args, **kwargs): pass
    class BehavioralFusionEngine:
        def __init__(self, *args, **kwargs): pass
    class LipSyncAnalyzer:
        def __init__(self, *args, **kwargs): pass
    class AnomalyDetector:
        def __init__(self, *args, **kwargs): pass
        def compute_dishonesty_index(self, *args, **kwargs): return {}
    class BehavioralConsistencyAnalyzer:
        def __init__(self, *args, **kwargs): pass
        def compute_consistency_score(self, *args, **kwargs): return {}
    class MicroExpressionDetector:
        def __init__(self, *args, **kwargs): pass
        def detect_micro_bursts(self, *args, **kwargs): return {}
    class TextDeceptionDetector:
        def __init__(self, *args, **kwargs): pass
        def predict(self, *args, **kwargs): return {}
        def analyze_transcript(self, *args, **kwargs): return {}

api_bp = Blueprint('api', __name__)

# Initialize ML models (singleton pattern) - only if available
if ML_AVAILABLE:
    emotion_detector = EmotionDetector(backend='deepface')
    audio_analyzer = AudioAnalyzer()
    gaze_tracker = GazeTracker()
    fusion_engine = BehavioralFusionEngine()
    lip_sync_analyzer = LipSyncAnalyzer()
    anomaly_detector = AnomalyDetector(sensitivity='medium')
    consistency_analyzer = BehavioralConsistencyAnalyzer(segment_count=5)
    micro_expression_detector = MicroExpressionDetector(window_size=5, burst_threshold=3)
    text_deception_detector = TextDeceptionDetector(model_path='models/text_deception_model.pkl')
else:
    emotion_detector = EmotionDetector()
    audio_analyzer = AudioAnalyzer()
    gaze_tracker = GazeTracker()
    fusion_engine = BehavioralFusionEngine()
    lip_sync_analyzer = LipSyncAnalyzer()
    anomaly_detector = AnomalyDetector()
    consistency_analyzer = BehavioralConsistencyAnalyzer()
    micro_expression_detector = MicroExpressionDetector()

# Thread pool for async processing
executor = ThreadPoolExecutor(max_workers=4)

# Video processor
video_processor = VideoProcessor(Config.UPLOAD_FOLDER)

@api_bp.route('/system_check', methods=['POST'])
def system_check():
    """Check system readiness"""
    try:
        db = get_db()
        if db is None:
            return jsonify({"status": "error", "message": "Database not initialized"}), 500
        
        # Check ML models
        models_ready = ML_AVAILABLE and all([
            emotion_detector is not None,
            audio_analyzer is not None,
            gaze_tracker is not None
        ])
        
        return jsonify({
            "status": "success",
            "database": "connected",
            "models_ready": models_ready,
            "upload_folder": Config.UPLOAD_FOLDER
        }), 200
    except Exception as e:
        logger.error(f"System check error: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/start_session', methods=['POST'])
def start_session():
    """Start a new evaluation session"""
    try:
        data = request.get_json()
        candidate_id = data.get('candidate_id', str(uuid.uuid4()))
        session_id = str(uuid.uuid4())
        
        db = get_db()
        session_data = {
            "session_id": session_id,
            "candidate_id": candidate_id,
            "started_at": datetime.utcnow(),
            "status": "active",
            "chunks_received": 0,
            "metadata": data.get('metadata', {})
        }
        
        db.sessions.insert_one(session_data)
        
        logger.info(f"Session started: {session_id} for candidate {candidate_id}")
        
        return jsonify({
            "status": "success",
            "session_id": session_id,
            "candidate_id": candidate_id
        }), 200
    except Exception as e:
        logger.error(f"Error starting session: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/upload_chunk', methods=['POST'])
def upload_chunk():
    """Upload video/audio chunk"""
    try:
        session_id = request.form.get('session_id')
        chunk_number = int(request.form.get('chunk_number', 0))
        timestamp = float(request.form.get('timestamp', 0))
        
        if not session_id:
            return jsonify({"status": "error", "message": "session_id required"}), 400
        
        # Save chunk
        if 'video' in request.files:
            video_file = request.files['video']
            chunk_filename = f"{session_id}_chunk_{chunk_number}.webm"
            chunk_path = os.path.join(Config.UPLOAD_FOLDER, chunk_filename)
            video_file.save(chunk_path)
        
        if 'audio' in request.files:
            audio_file = request.files['audio']
            audio_filename = f"{session_id}_audio_{chunk_number}.wav"
            audio_path = os.path.join(Config.UPLOAD_FOLDER, audio_filename)
            audio_file.save(audio_path)
        
        # Update session
        db = get_db()
        db.sessions.update_one(
            {"session_id": session_id},
            {"$inc": {"chunks_received": 1}}
        )
        
        # Process chunk asynchronously (lightweight edge processing)
        executor.submit(process_chunk_edge, session_id, chunk_number, timestamp, chunk_path if 'video' in request.files else None)
        
        return jsonify({
            "status": "success",
            "chunk_number": chunk_number,
            "message": "Chunk received"
        }), 200
    except Exception as e:
        logger.error(f"Error uploading chunk: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

def process_chunk_edge(session_id, chunk_number, timestamp, chunk_path):
    """Lightweight edge processing for real-time flags"""
    try:
        if chunk_path and os.path.exists(chunk_path):
            # Quick face detection
            import cv2
            cap = cv2.VideoCapture(chunk_path)
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                # Quick face count check
                emotion_result = emotion_detector.detect_emotions(frame)
                face_count = emotion_result.get('face_count', 0)
                
                db = get_db()
                if face_count > 1:
                    # Flag multiple faces
                    db.integrity_flags.insert_one({
                        "session_id": session_id,
                        "timestamp": timestamp,
                        "flag_type": "multiple_faces",
                        "severity": "medium",
                        "description": f"Detected {face_count} faces",
                        "metadata": {"chunk_number": chunk_number}
                    })
                elif face_count == 0:
                    # Flag face absent
                    db.integrity_flags.insert_one({
                        "session_id": session_id,
                        "timestamp": timestamp,
                        "flag_type": "face_absent",
                        "severity": "high",
                        "description": "No face detected",
                        "metadata": {"chunk_number": chunk_number}
                    })
    except Exception as e:
        logger.error(f"Error in edge processing: {str(e)}")

@api_bp.route('/end_session', methods=['POST'])
def end_session():
    """End evaluation session"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({"status": "error", "message": "session_id required"}), 400
        
        db = get_db()
        session = db.sessions.find_one({"session_id": session_id})
        
        if not session:
            return jsonify({"status": "error", "message": "Session not found"}), 404
        
        # Update session
        started_at = session.get('started_at')
        ended_at = datetime.utcnow()
        duration = (ended_at - started_at).total_seconds() if started_at else 0
        
        db.sessions.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "ended_at": ended_at,
                    "status": "completed",
                    "total_duration": duration
                }
            }
        )
        
        # Merge chunks asynchronously
        executor.submit(merge_session_chunks, session_id)
        
        logger.info(f"Session ended: {session_id}")
        
        return jsonify({
            "status": "success",
            "session_id": session_id,
            "duration": duration
        }), 200
    except Exception as e:
        logger.error(f"Error ending session: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

def merge_session_chunks(session_id):
    """Merge video chunks for a session"""
    try:
        # Find all chunks for session
        chunk_files = [f for f in os.listdir(Config.UPLOAD_FOLDER) 
                      if f.startswith(f"{session_id}_chunk_")]
        chunk_files.sort(key=lambda x: int(x.split('_')[-1].split('.')[0]))
        chunk_paths = [os.path.join(Config.UPLOAD_FOLDER, f) for f in chunk_files]
        
        if chunk_paths:
            # Merge video
            merged_video_path = os.path.join(Config.UPLOAD_FOLDER, f"{session_id}_merged.mp4")
            video_processor.merge_video_chunks(chunk_paths, merged_video_path)
            
            # Extract audio
            audio_path = os.path.join(Config.UPLOAD_FOLDER, f"{session_id}_audio.wav")
            video_processor.extract_audio(merged_video_path, audio_path)
            
            # Update session
            db = get_db()
            db.sessions.update_one(
                {"session_id": session_id},
                {
                    "$set": {
                        "video_path": merged_video_path,
                        "audio_path": audio_path
                    }
                }
            )
    except Exception as e:
        logger.error(f"Error merging chunks: {str(e)}")

@api_bp.route('/check_video_ready/<session_id>', methods=['GET'])
def check_video_ready(session_id):
    """Check if video is ready for analysis"""
    try:
        db = get_db()
        session = db.sessions.find_one({"session_id": session_id})
        
        if not session:
            return jsonify({"status": "error", "message": "Session not found"}), 404
        
        video_path = session.get('video_path')
        
        if video_path and os.path.exists(video_path):
            return jsonify({
                "status": "success",
                "ready": True,
                "video_path": video_path
            }), 200
        else:
            return jsonify({
                "status": "success",
                "ready": False,
                "message": "Video still processing"
            }), 200
    except Exception as e:
        logger.error(f"Error checking video status: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/run_full_analysis/<session_id>', methods=['POST'])
def run_full_analysis(session_id):
    """Run full ML analysis on session"""
    try:
        db = get_db()
        session = db.sessions.find_one({"session_id": session_id})
        
        if not session:
            return jsonify({"status": "error", "message": "Session not found"}), 404
        
        video_path = session.get('video_path')
        audio_path = session.get('audio_path')
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({"status": "error", "message": "Video not found"}), 404
        
        # Run analysis asynchronously
        executor.submit(process_full_analysis, session_id, video_path, audio_path)
        
        return jsonify({
            "status": "success",
            "message": "Analysis started",
            "session_id": session_id
        }), 200
    except Exception as e:
        logger.error(f"Error starting analysis: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

def process_full_analysis(session_id, video_path, audio_path):
    """Full ML analysis pipeline"""
    try:
        logger.info(f"Starting full analysis for session {session_id}")
        
        # Extract frames
        frames = video_processor.extract_frames(video_path, sample_rate=Config.FRAME_SAMPLE_RATE)
        
        # Process frames for emotion and gaze
        frame_emotions = []
        gaze_frames = []
        
        for frame_number, timestamp, frame in frames:
            # Emotion detection
            emotion_result = emotion_detector.detect_emotions(frame)
            emotion_data = {
                "session_id": session_id,
                "frame_number": frame_number,
                "timestamp": timestamp,
                **emotion_result
            }
            frame_emotions.append(emotion_data)
            
            # Gaze tracking
            gaze_result = gaze_tracker.track_gaze(frame)
            gaze_data = {
                "session_id": session_id,
                "frame_number": frame_number,
                "timestamp": timestamp,
                **gaze_result
            }
            gaze_frames.append(gaze_data)
        
        # Save to database
        db = get_db()
        if frame_emotions:
            db.frame_emotions.insert_many(frame_emotions)
        if gaze_frames:
            db.gaze_frames.insert_many(gaze_frames)
        
        # Process audio windows
        if audio_path and os.path.exists(audio_path):
            import librosa
            y, sr = librosa.load(audio_path)
            duration = len(y) / sr
            
            audio_windows = []
            window_size = Config.AUDIO_WINDOW_SIZE
            current_time = 0
            
            while current_time < duration:
                audio_result = audio_analyzer.analyze_audio_window(
                    audio_path, start_time=current_time, duration=window_size
                )
                window_data = {
                    "session_id": session_id,
                    "window_id": f"{session_id}_audio_{current_time}",
                    "timestamp": current_time,
                    "duration": min(window_size, duration - current_time),
                    **audio_result
                }
                audio_windows.append(window_data)
                current_time += window_size
            
            if audio_windows:
                db.audio_windows.insert_many(audio_windows)
            
            # Lip-sync analysis
            phoneme_timings = audio_analyzer.extract_phoneme_timings(audio_path)
            video_frames_list = [frame for _, _, frame in frames]
            frame_timestamps_list = [ts for _, ts, _ in frames]
            
            lip_sync_result = lip_sync_analyzer.analyze_lip_sync(
                video_frames_list, frame_timestamps_list, phoneme_timings, duration
            )
            
            lip_sync_data = {
                "session_id": session_id,
                "window_id": f"{session_id}_lipsync",
                "timestamp": 0,
                "duration": duration,
                **lip_sync_result,
                "phoneme_timings": phoneme_timings
            }
            db.lip_sync_scores.insert_one(lip_sync_data)
        
        # Behavioral fusion
        fusion_results = fusion_engine.fuse_behavioral_data(
            frame_emotions, 
            audio_windows if audio_path else [],
            gaze_frames,
            [lip_sync_data] if audio_path else None
        )
        
        # Add session_id to fusion results
        for result in fusion_results:
            result['session_id'] = session_id
        
        if fusion_results:
            db.fusion_results.insert_many(fusion_results)
        
        # Generate HR insights
        generate_hr_insights(session_id, frame_emotions, audio_windows, gaze_frames, fusion_results)
        
        logger.info(f"Full analysis completed for session {session_id}")
    except Exception as e:
        logger.error(f"Error in full analysis: {str(e)}")

def generate_hr_insights(session_id, frame_emotions, audio_windows, gaze_frames, fusion_results):
    """Generate HR dashboard insights"""
    try:
        db = get_db()
        session = db.sessions.find_one({"session_id": session_id})
        candidate_id = session.get('candidate_id', '')
        
        # Get integrity flags
        flags = list(db.integrity_flags.find({"session_id": session_id}))
        
        # Compute summary metrics
        if fusion_results:
            avg_dissonance = np.mean([f.get('emotional_dissonance', 0) for f in fusion_results])
            avg_cognitive_load = np.mean([f.get('cognitive_load', 0) for f in fusion_results])
            avg_stress = np.mean([f.get('stress_level', 0) for f in fusion_results])
        else:
            avg_dissonance = avg_cognitive_load = avg_stress = 0.5
        
        # Gaze metrics
        if gaze_frames:
            gaze_off_count = sum([1 for g in gaze_frames if g.get('gaze_class') == 'offscreen'])
            gaze_off_percentage = gaze_off_count / len(gaze_frames) if gaze_frames else 0
        else:
            gaze_off_percentage = 0
        
        # Face absent percentage
        if frame_emotions:
            face_absent_count = sum([1 for e in frame_emotions if not e.get('face_detected', False)])
            face_absent_percentage = face_absent_count / len(frame_emotions) if frame_emotions else 0
        else:
            face_absent_percentage = 0
        
        # Authenticity and cheating scores
        lip_sync_data = db.lip_sync_scores.find_one({"session_id": session_id})
        authenticity_score = lip_sync_data.get('authenticity_score', 0.5) if lip_sync_data else 0.5
        playback_probability = lip_sync_data.get('playback_probability', 0.5) if lip_sync_data else 0.5
        
        # Behavioral risk
        if fusion_results:
            avg_behavioral_risk = np.mean([f.get('behavioral_risk', 0) for f in fusion_results])
        else:
            avg_behavioral_risk = 0.5
        
        # Stress variance
        if fusion_results:
            stress_values = [f.get('stress_level', 0) for f in fusion_results]
            stress_variance = float(np.var(stress_values)) if stress_values else 0.0
        else:
            stress_variance = 0.0
        
        # Timeline data
        timeline = {
            "emotional_dissonance": [{"time": f.get('timestamp', 0), "value": f.get('emotional_dissonance', 0)} 
                                     for f in fusion_results],
            "gaze_stability": [{"time": f.get('timestamp', 0), "value": f.get('gaze_stability', 0)} 
                              for f in fusion_results],
            "cognitive_load": [{"time": f.get('timestamp', 0), "value": f.get('cognitive_load', 0)} 
                              for f in fusion_results],
            "lip_sync_deviation": [{"time": lip_sync_data.get('timestamp', 0), 
                                   "value": lip_sync_data.get('sync_deviation', 1.0)}] if lip_sync_data else [],
            "stress_curve": [{"time": f.get('timestamp', 0), "value": f.get('stress_level', 0)} 
                            for f in fusion_results]
        }
        
        # Anomaly detection (peaks) - OLD METHOD
        anomalies = detect_anomalies(fusion_results)
        
        # COMPREHENSIVE DISHONESTY/ANOMALY INDEX
        dishonesty_analysis = anomaly_detector.compute_dishonesty_index(
            fusion_results=fusion_results,
            gaze_data=gaze_frames,
            face_emotions=frame_emotions,
            audio_emotions=audio_windows,
            integrity_flags=flags
        )
        
        # BEHAVIORAL CONSISTENCY SCORE
        consistency_analysis = consistency_analyzer.compute_consistency_score(
            fusion_results=fusion_results,
            face_emotions=frame_emotions,
            gaze_data=gaze_frames,
            audio_emotions=audio_windows
        )
        
        # MICRO-EXPRESSION BURST DETECTION
        micro_burst_analysis = micro_expression_detector.detect_micro_bursts(
            face_emotions=frame_emotions,
            audio_emotions=audio_windows
        )
        
        # Create HR insight document
        hr_insight = {
            "session_id": session_id,
            "candidate_id": candidate_id,
            "generated_at": datetime.utcnow(),
            "summary": {
                "authenticity_score": float(authenticity_score),
                "cheating_suspicion_score": float(playback_probability),
                "behavioral_risk_index": float(avg_behavioral_risk),
                "stress_variance": float(stress_variance),
                "total_flags": len(flags),
                "critical_flags": sum([1 for f in flags if f.get('severity') == 'critical']),
                # NEW: Advanced Analysis Scores
                "dishonesty_index": dishonesty_analysis.get('dishonesty_index', 0.0),
                "risk_level": dishonesty_analysis.get('risk_level', 'unknown'),
                "behavioral_consistency_score": consistency_analysis.get('behavioral_consistency_score', 0.0),
                "consistency_level": consistency_analysis.get('consistency_level', 'unknown'),
                "micro_burst_frequency": micro_burst_analysis.get('burst_frequency', 0.0),
                "micro_burst_risk": micro_burst_analysis.get('risk_assessment', {}).get('risk_level', 'unknown')
            },
            "timeline": timeline,
            "anomalies": anomalies,  # Keep old anomalies for backward compatibility
            # NEW: Comprehensive anomaly analysis
            "dishonesty_analysis": {
                "dishonesty_index": dishonesty_analysis.get('dishonesty_index', 0.0),
                "risk_level": dishonesty_analysis.get('risk_level', 'unknown'),
                "component_scores": dishonesty_analysis.get('component_scores', {}),
                "detected_anomalies": dishonesty_analysis.get('anomalies', []),
                "anomaly_count": dishonesty_analysis.get('anomaly_count', 0),
                "critical_anomalies": dishonesty_analysis.get('critical_anomalies', 0),
                "high_anomalies": dishonesty_analysis.get('high_anomalies', 0),
                "recommendations": dishonesty_analysis.get('recommendations', [])
            },
            # NEW: Behavioral Consistency Analysis
            "behavioral_consistency": {
                "consistency_score": consistency_analysis.get('behavioral_consistency_score', 0.0),
                "consistency_level": consistency_analysis.get('consistency_level', 'unknown'),
                "component_scores": consistency_analysis.get('component_scores', {}),
                "segment_analysis": consistency_analysis.get('segment_analysis', {}),
                "variability_metrics": consistency_analysis.get('variability_metrics', {}),
                "trend_analysis": consistency_analysis.get('trend_analysis', {}),
                "insights": consistency_analysis.get('insights', []),
                "interpretation": consistency_analysis.get('interpretation', '')
            },
            # NEW: Micro-Expression Burst Analysis
            "micro_expression_bursts": {
                "total_bursts": micro_burst_analysis.get('total_bursts', 0),
                "burst_frequency": micro_burst_analysis.get('burst_frequency', 0.0),
                "burst_types": micro_burst_analysis.get('burst_types', {}),
                "detected_events": micro_burst_analysis.get('detected_events', []),
                "burst_patterns": micro_burst_analysis.get('burst_patterns', {}),
                "high_risk_periods": micro_burst_analysis.get('high_risk_periods', []),
                "statistics": micro_burst_analysis.get('statistics', {}),
                "insights": micro_burst_analysis.get('insights', []),
                "risk_assessment": micro_burst_analysis.get('risk_assessment', {})
            },
            "metrics": {
                "avg_emotional_dissonance": float(avg_dissonance),
                "avg_cognitive_load": float(avg_cognitive_load),
                "avg_stress": float(avg_stress),
                "gaze_off_percentage": float(gaze_off_percentage),
                "face_absent_percentage": float(face_absent_percentage),
                # NEW: Add consistency and burst metrics to summary
                "behavioral_consistency_score": consistency_analysis.get('behavioral_consistency_score', 0.0),
                "micro_burst_frequency": micro_burst_analysis.get('burst_frequency', 0.0)
            }
        }
        
        db.hr_insights.insert_one(hr_insight)
        logger.info(f"HR insights generated for session {session_id}")
    except Exception as e:
        logger.error(f"Error generating HR insights: {str(e)}")

def detect_anomalies(fusion_results):
    """Detect anomalies in fusion results"""
    anomalies = []
    if not fusion_results or len(fusion_results) < 3:
        return anomalies
    
    # Detect peaks in stress, dissonance, etc.
    stress_values = [f.get('stress_level', 0) for f in fusion_results]
    dissonance_values = [f.get('emotional_dissonance', 0) for f in fusion_results]
    
    # Simple peak detection (values > mean + 2*std)
    if stress_values:
        stress_mean = np.mean(stress_values)
        stress_std = np.std(stress_values)
        threshold = stress_mean + 2 * stress_std
        
        for i, f in enumerate(fusion_results):
            if f.get('stress_level', 0) > threshold:
                anomalies.append({
                    "type": "stress_peak",
                    "timestamp": f.get('timestamp', 0),
                    "value": f.get('stress_level', 0),
                    "severity": "high" if f.get('stress_level', 0) > stress_mean + 3 * stress_std else "medium"
                })
    
    return anomalies

@api_bp.route('/get_summary/<session_id>', methods=['GET'])
def get_summary(session_id):
    """Get HR summary for session"""
    try:
        db = get_db()
        
        # Try summaries collection first (for demo sessions)
        insight = db.summaries.find_one({"session_id": session_id})
        
        # Fall back to hr_insights for analyzed sessions
        if not insight:
            insight = db.hr_insights.find_one({"session_id": session_id}, sort=[("generated_at", -1)])
        
        if not insight:
            return jsonify({"status": "error", "message": "Summary not found. Run analysis first."}), 404
        
        # Remove MongoDB _id
        insight.pop('_id', None)
        
        return jsonify({
            "status": "success",
            **insight
        }), 200
    except Exception as e:
        logger.error(f"Error getting summary: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/get_timeline/<session_id>', methods=['GET'])
def get_timeline(session_id):
    """Get detailed timeline data for session"""
    try:
        db = get_db()
        
        # Get fusion results
        fusion_results = list(db.fusion_results.find({"session_id": session_id}).sort("timestamp", 1))
        
        # Get integrity flags
        flags = list(db.integrity_flags.find({"session_id": session_id}).sort("timestamp", 1))
        
        # Get frame emotions
        frame_emotions = list(db.frame_emotions.find({"session_id": session_id}).sort("timestamp", 1))
        
        # Get gaze frames
        gaze_frames = list(db.gaze_frames.find({"session_id": session_id}).sort("timestamp", 1))
        
        # Get audio windows
        audio_windows = list(db.audio_windows.find({"session_id": session_id}).sort("timestamp", 1))
        
        # Get lip sync scores
        lip_sync_scores = list(db.lip_sync_scores.find({"session_id": session_id}).sort("timestamp", 1))
        
        # Format timeline
        timeline_data = {
            "fusion_results": fusion_results,
            "integrity_flags": flags,
            "frame_emotions": frame_emotions,
            "gaze_frames": gaze_frames,
            "audio_windows": audio_windows,
            "lip_sync_scores": lip_sync_scores
        }
        
        # Remove MongoDB _id from all collections
        for collection in timeline_data.values():
            if isinstance(collection, list):
                for item in collection:
                    item.pop('_id', None)
        
        return jsonify({
            "status": "success",
            **timeline_data
        }), 200
    except Exception as e:
        logger.error(f"Error getting timeline: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/get_dishonesty_analysis/<session_id>', methods=['GET'])
def get_dishonesty_analysis(session_id):
    """Get comprehensive dishonesty/anomaly analysis for session"""
    try:
        db = get_db()
        insight = db.hr_insights.find_one({"session_id": session_id}, sort=[("generated_at", -1)])
        
        if not insight:
            return jsonify({"status": "error", "message": "Analysis not found. Run full analysis first."}), 404
        
        dishonesty_analysis = insight.get('dishonesty_analysis', {})
        
        if not dishonesty_analysis:
            return jsonify({"status": "error", "message": "Dishonesty analysis not available"}), 404
        
        return jsonify({
            "status": "success",
            "dishonesty_analysis": dishonesty_analysis
        }), 200
    except Exception as e:
        logger.error(f"Error getting dishonesty analysis: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/get_behavioral_consistency/<session_id>', methods=['GET'])
def get_behavioral_consistency(session_id):
    """Get behavioral consistency analysis for session"""
    try:
        db = get_db()
        insight = db.hr_insights.find_one({"session_id": session_id}, sort=[("generated_at", -1)])
        
        if not insight:
            return jsonify({"status": "error", "message": "Analysis not found. Run full analysis first."}), 404
        
        consistency_analysis = insight.get('behavioral_consistency', {})
        
        if not consistency_analysis:
            return jsonify({"status": "error", "message": "Behavioral consistency analysis not available"}), 404
        
        return jsonify({
            "status": "success",
            "behavioral_consistency": consistency_analysis
        }), 200
    except Exception as e:
        logger.error(f"Error getting behavioral consistency: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/get_micro_expression_bursts/<session_id>', methods=['GET'])
def get_micro_expression_bursts(session_id):
    """Get micro-expression burst analysis for session"""
    try:
        db = get_db()
        insight = db.hr_insights.find_one({"session_id": session_id}, sort=[("generated_at", -1)])
        
        if not insight:
            return jsonify({"status": "error", "message": "Analysis not found. Run full analysis first."}), 404
        
        micro_burst_analysis = insight.get('micro_expression_bursts', {})
        
        if not micro_burst_analysis:
            return jsonify({"status": "error", "message": "Micro-expression burst analysis not available"}), 404
        
        return jsonify({
            "status": "success",
            "micro_expression_bursts": micro_burst_analysis
        }), 200
    except Exception as e:
        logger.error(f"Error getting micro-expression bursts: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/analyze_text', methods=['POST'])
def analyze_text():
    """Analyze text for deception (single statement)"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({"status": "error", "message": "Text is required"}), 400
        
        # Analyze text
        result = text_deception_detector.predict(text)
        
        return jsonify({
            "status": "success",
            "analysis": result
        }), 200
    except Exception as e:
        logger.error(f"Error analyzing text: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/analyze_transcript', methods=['POST'])
def analyze_transcript():
    """Analyze full transcript for deception"""
    try:
        data = request.get_json()
        transcript = data.get('transcript', '')
        session_id = data.get('session_id', None)
        
        if not transcript:
            return jsonify({"status": "error", "message": "Transcript is required"}), 400
        
        # Analyze transcript
        result = text_deception_detector.analyze_transcript(transcript)
        
        # If session_id provided, save to database
        if session_id and 'error' not in result:
            db = get_db()
            text_analysis_doc = {
                "session_id": session_id,
                "analyzed_at": datetime.utcnow(),
                "transcript": transcript,
                "analysis": result
            }
            db.text_analyses.insert_one(text_analysis_doc)
        
        return jsonify({
            "status": "success",
            "analysis": result
        }), 200
    except Exception as e:
        logger.error(f"Error analyzing transcript: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/get_text_analysis/<session_id>', methods=['GET'])
def get_text_analysis(session_id):
    """Get text analysis for session"""
    try:
        db = get_db()
        analysis = db.text_analyses.find_one({"session_id": session_id}, sort=[("analyzed_at", -1)])
        
        if not analysis:
            return jsonify({"status": "error", "message": "Text analysis not found"}), 404
        
        # Remove MongoDB _id
        analysis.pop('_id', None)
        
        return jsonify({
            "status": "success",
            "text_analysis": analysis
        }), 200
    except Exception as e:
        logger.error(f"Error getting text analysis: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/live_proctoring_event', methods=['POST'])
def live_proctoring_event():
    """Receive real-time proctoring events from client"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        event_type = data.get('event_type')
        timestamp = data.get('timestamp', 0)
        
        if not session_id or not event_type:
            return jsonify({"status": "error", "message": "session_id and event_type required"}), 400
        
        db = get_db()
        flag_data = {
            "session_id": session_id,
            "timestamp": timestamp,
            "flag_type": event_type,
            "severity": data.get('severity', 'low'),
            "description": data.get('description', ''),
            "metadata": data.get('metadata', {})
        }
        
        db.integrity_flags.insert_one(flag_data)
        
        return jsonify({"status": "success"}), 200
    except Exception as e:
        logger.error(f"Error processing proctoring event: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/generate_benchmark_report/<session_id>', methods=['POST'])
def generate_benchmark_report_endpoint(session_id):
    """Generate benchmark report PDF for a session"""
    try:
        from reports.benchmark_report import generate_benchmark_report
        from reports.sample_data import (
            sample_session_metrics,
            sample_model_metrics,
            sample_stress_test,
            sample_dissonance,
            sample_lip_sync,
            sample_false_positive_rates
        )
        from flask import send_file
        from pathlib import Path
        
        db = get_db()
        session = db.sessions.find_one({"session_id": session_id})
        
        if not session:
            return jsonify({"status": "error", "message": "Session not found"}), 404
        
        # Get session metrics from HR insights
        insight = db.hr_insights.find_one({"session_id": session_id}, sort=[("generated_at", -1)])
        
        if insight:
            session_metrics = {
                'avg_dissonance': insight.get('metrics', {}).get('avg_emotional_dissonance', 0.3),
                'max_dissonance': max([d.get('value', 0) for d in insight.get('timeline', {}).get('emotional_dissonance', [])] or [0]),
                'gaze_stability_index': 1.0 - insight.get('metrics', {}).get('gaze_off_percentage', 0.2),
                'lip_sync_integrity': insight.get('summary', {}).get('authenticity_score', 0.8),
                'authenticity_score': insight.get('summary', {}).get('authenticity_score', 0.8),
                'cheating_risk_score': insight.get('summary', {}).get('cheating_suspicion_score', 0.2)
            }
        else:
            session_metrics = sample_session_metrics()
        
        # Get dissonance data from timeline
        if insight:
            dissonance_data = [d.get('value', 0) for d in insight.get('timeline', {}).get('emotional_dissonance', [])]
        else:
            dissonance_data = sample_dissonance()
        
        # Get false positive rates from integrity flags
        flags = list(db.integrity_flags.find({"session_id": session_id}))
        total_flags = len(flags)
        if total_flags > 0:
            false_positive_rates = {
                'Multi-face Detection': sum(1 for f in flags if f.get('flag_type') == 'multiple_faces') / max(total_flags, 1),
                'Gaze Instability': sum(1 for f in flags if 'gaze' in f.get('flag_type', '').lower()) / max(total_flags, 1),
                'Lip-sync Mismatch': sum(1 for f in flags if 'lip' in f.get('flag_type', '').lower()) / max(total_flags, 1),
                'Dissonance Spikes': sum(1 for f in flags if 'dissonance' in f.get('flag_type', '').lower()) / max(total_flags, 1),
                'Face Absence': sum(1 for f in flags if f.get('flag_type') == 'face_absent') / max(total_flags, 1)
            }
        else:
            false_positive_rates = sample_false_positive_rates()
        
        # Use sample data for model metrics and stress test (in production, collect from actual runs)
        model_metrics = sample_model_metrics()
        stress_test = sample_stress_test()
        lip_sync_data = sample_lip_sync()
        
        # Generate report
        reports_dir = Path(__file__).parent.parent / 'reports'
        reports_dir.mkdir(exist_ok=True)
        output_path = reports_dir / f"benchmark_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        generate_benchmark_report(
            session_metrics,
            model_metrics,
            stress_test,
            dissonance_data,
            lip_sync_data,
            str(output_path),
            false_positive_rates
        )
        
        return jsonify({
            "status": "success",
            "message": "Benchmark report generated",
            "report_path": str(output_path),
            "download_url": f"/api/download_report/{output_path.name}"
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating benchmark report: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/download_report/<filename>', methods=['GET'])
def download_report(filename):
    """Download generated benchmark report"""
    try:
        from flask import send_file
        from pathlib import Path
        
        reports_dir = Path(__file__).parent.parent / 'reports'
        file_path = reports_dir / filename
        
        if not file_path.exists():
            return jsonify({"status": "error", "message": "Report not found"}), 404
        
        return send_file(str(file_path), as_attachment=True, download_name=filename)
    except Exception as e:
        logger.error(f"Error downloading report: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/sessions', methods=['GET'])
def get_sessions():
    """Get list of all sessions"""
    try:
        db = get_db()
        sessions = list(db.sessions.find().sort("started_at", -1))
        
        # Format sessions for frontend
        session_list = []
        for session in sessions:
            session_list.append({
                "session_id": session.get("session_id"),
                "candidate_id": session.get("candidate_id"),
                "started_at": session.get("started_at").isoformat() if session.get("started_at") else None,
                "ended_at": session.get("ended_at").isoformat() if session.get("ended_at") else None,
                "status": session.get("status"),
                "total_duration": session.get("total_duration", 0)
            })
        
        return jsonify({
            "status": "success",
            "sessions": session_list
        }), 200
    except Exception as e:
        logger.error(f"Error fetching sessions: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

