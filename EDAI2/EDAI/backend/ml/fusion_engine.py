"""
Behavioral Data Fusion Engine
Computes emotional dissonance, cognitive load, stress curves, and behavioral risk
"""
import numpy as np
from typing import List, Dict
from scipy import signal
import logging

logger = logging.getLogger(__name__)

class BehavioralFusionEngine:
    def __init__(self, window_size=5.0):
        """
        Initialize fusion engine
        Args:
            window_size: Time window in seconds for fusion analysis
        """
        self.window_size = window_size
        logger.info("BehavioralFusionEngine initialized")
    
    def fuse_behavioral_data(self, 
                           face_emotions: List[Dict],
                           audio_emotions: List[Dict],
                           gaze_data: List[Dict],
                           lip_sync_scores: List[Dict] = None) -> List[Dict]:
        """
        Fuse multimodal behavioral data
        Args:
            face_emotions: List of face emotion dicts with timestamp
            audio_emotions: List of audio emotion dicts with timestamp
            gaze_data: List of gaze dicts with timestamp
            lip_sync_scores: Optional list of lip-sync scores
        Returns:
            List of fusion result dicts
        """
        try:
            # Align time series
            aligned_data = self._align_time_series(face_emotions, audio_emotions, gaze_data, lip_sync_scores)
            
            # Compute fusion metrics for each window
            fusion_results = []
            for window_data in aligned_data:
                result = self._compute_fusion_metrics(window_data)
                fusion_results.append(result)
            
            return fusion_results
        except Exception as e:
            logger.error(f"Error in behavioral fusion: {str(e)}")
            return []
    
    def _align_time_series(self, face_emotions, audio_emotions, gaze_data, lip_sync_scores):
        """Align multimodal time series data"""
        # Create time windows
        all_timestamps = set()
        for data_list in [face_emotions, audio_emotions, gaze_data]:
            if data_list:
                all_timestamps.update([d.get('timestamp', 0) for d in data_list])
        
        if not all_timestamps:
            return []
        
        min_time = min(all_timestamps)
        max_time = max(all_timestamps)
        
        # Create sliding windows
        windows = []
        current_time = min_time
        
        while current_time < max_time:
            window_end = current_time + self.window_size
            
            # Collect data in this window
            window_face = [e for e in face_emotions if current_time <= e.get('timestamp', 0) < window_end]
            window_audio = [e for e in audio_emotions if current_time <= e.get('timestamp', 0) < window_end]
            window_gaze = [g for g in gaze_data if current_time <= g.get('timestamp', 0) < window_end]
            window_lip = []
            if lip_sync_scores:
                window_lip = [l for l in lip_sync_scores if current_time <= l.get('timestamp', 0) < window_end]
            
            if window_face or window_audio or window_gaze:
                windows.append({
                    'timestamp': current_time,
                    'duration': self.window_size,
                    'face_emotions': window_face,
                    'audio_emotions': window_audio,
                    'gaze_data': window_gaze,
                    'lip_sync': window_lip
                })
            
            current_time += self.window_size / 2  # 50% overlap
        
        return windows
    
    def _compute_fusion_metrics(self, window_data: Dict) -> Dict:
        """Compute fusion metrics for a time window"""
        try:
            # Aggregate emotions in window
            face_emotion_avg = self._average_emotions(window_data.get('face_emotions', []))
            audio_emotion_avg = self._average_emotions(window_data.get('audio_emotions', []))
            
            # Compute emotional dissonance
            emotional_dissonance = self._compute_emotional_dissonance(face_emotion_avg, audio_emotion_avg)
            
            # Compute cognitive load
            cognitive_load = self._estimate_cognitive_load(
                face_emotion_avg, audio_emotion_avg, window_data.get('gaze_data', [])
            )
            
            # Compute stress and anxiety levels
            stress_level = self._estimate_stress(face_emotion_avg, audio_emotion_avg, window_data.get('gaze_data', []))
            anxiety_level = self._estimate_anxiety(face_emotion_avg, audio_emotion_avg)
            
            # Compute gaze stability
            gaze_stability = self._compute_gaze_stability(window_data.get('gaze_data', []))
            
            # Get dominant gaze pattern
            gaze_pattern = self._get_dominant_gaze_pattern(window_data.get('gaze_data', []))
            
            # Get lip sync score if available
            lip_sync_score = None
            if window_data.get('lip_sync'):
                lip_sync_score = np.mean([l.get('sync_deviation', 1.0) for l in window_data['lip_sync']])
            
            # Compute behavioral risk
            behavioral_risk = self._compute_behavioral_risk(
                emotional_dissonance, cognitive_load, stress_level, gaze_stability, lip_sync_score
            )
            
            return {
                'session_id': window_data.get('session_id', ''),
                'timestamp': window_data.get('timestamp', 0),
                'window_duration': window_data.get('duration', self.window_size),
                'emotional_dissonance': float(emotional_dissonance),
                'cognitive_load': float(cognitive_load),
                'stress_level': float(stress_level),
                'anxiety_level': float(anxiety_level),
                'gaze_stability': float(gaze_stability),
                'behavioral_risk': float(behavioral_risk),
                'face_emotion': face_emotion_avg,
                'audio_emotion': audio_emotion_avg,
                'gaze_pattern': gaze_pattern,
                'lip_sync_score': float(lip_sync_score) if lip_sync_score is not None else None
            }
        except Exception as e:
            logger.error(f"Error computing fusion metrics: {str(e)}")
            return {}
    
    def _average_emotions(self, emotion_list: List[Dict]) -> Dict:
        """Average emotion vectors across a list"""
        if not emotion_list:
            return {}
        
        # Collect all emotion keys
        all_keys = set()
        for e in emotion_list:
            if isinstance(e, dict):
                emotion_vec = e.get('emotion_vector', {})
                if isinstance(emotion_vec, dict):
                    all_keys.update(emotion_vec.keys())
        
        # Average values
        avg_emotions = {}
        for key in all_keys:
            values = []
            for e in emotion_list:
                if isinstance(e, dict):
                    emotion_vec = e.get('emotion_vector', {})
                    if isinstance(emotion_vec, dict) and key in emotion_vec:
                        values.append(emotion_vec[key])
            if values:
                avg_emotions[key] = float(np.mean(values))
        
        # Normalize
        total = sum(avg_emotions.values())
        if total > 0:
            avg_emotions = {k: v / total for k, v in avg_emotions.items()}
        
        return avg_emotions
    
    def _compute_emotional_dissonance(self, face_emotion: Dict, audio_emotion: Dict) -> float:
        """
        Compute emotional dissonance using Euclidean distance
        Returns: 0-1 score (higher = more dissonance)
        """
        if not face_emotion or not audio_emotion:
            return 0.5
        
        # Get common emotion keys
        common_keys = set(face_emotion.keys()) & set(audio_emotion.keys())
        if not common_keys:
            return 0.5
        
        # Compute Euclidean distance
        face_vec = np.array([face_emotion.get(k, 0) for k in common_keys])
        audio_vec = np.array([audio_emotion.get(k, 0) for k in common_keys])
        
        distance = np.linalg.norm(face_vec - audio_vec)
        
        # Normalize to 0-1 (max distance is sqrt(2) for normalized vectors)
        normalized_distance = min(1.0, distance / np.sqrt(2))
        
        return float(normalized_distance)
    
    def _estimate_cognitive_load(self, face_emotion: Dict, audio_emotion: Dict, gaze_data: List[Dict]) -> float:
        """
        Estimate cognitive load (0-1)
        Higher load = stress, anxiety, gaze instability
        """
        load_factors = []
        
        # Stress indicators
        stress_emotions = ['angry', 'fear', 'anxiety']
        face_stress = sum([face_emotion.get(e, 0) for e in stress_emotions])
        audio_stress = sum([audio_emotion.get(e, 0) for e in stress_emotions])
        load_factors.append((face_stress + audio_stress) / 2)
        
        # Gaze instability
        if gaze_data:
            gaze_classes = [g.get('gaze_class', 'center') for g in gaze_data]
            offscreen_ratio = sum([1 for g in gaze_classes if g == 'offscreen']) / len(gaze_classes)
            load_factors.append(offscreen_ratio)
        
        # Emotional dissonance contributes to load
        dissonance = self._compute_emotional_dissonance(face_emotion, audio_emotion)
        load_factors.append(dissonance * 0.5)
        
        return float(min(1.0, np.mean(load_factors) if load_factors else 0.5))
    
    def _estimate_stress(self, face_emotion: Dict, audio_emotion: Dict, gaze_data: List[Dict]) -> float:
        """Estimate stress level (0-1)"""
        stress_emotions = ['angry', 'fear', 'sad']
        face_stress = sum([face_emotion.get(e, 0) for e in stress_emotions])
        audio_stress = sum([audio_emotion.get(e, 0) for e in stress_emotions])
        
        # Gaze instability indicates stress
        gaze_stress = 0.0
        if gaze_data:
            unstable_gaze = ['left', 'right', 'up', 'down', 'offscreen']
            gaze_classes = [g.get('gaze_class', 'center') for g in gaze_data]
            unstable_ratio = sum([1 for g in gaze_classes if g in unstable_gaze]) / len(gaze_classes)
            gaze_stress = unstable_ratio
        
        stress_score = (face_stress + audio_stress) / 2 * 0.7 + gaze_stress * 0.3
        return float(min(1.0, stress_score))
    
    def _estimate_anxiety(self, face_emotion: Dict, audio_emotion: Dict) -> float:
        """Estimate anxiety level (0-1)"""
        anxiety_emotions = ['fear', 'anxiety', 'surprise']
        face_anxiety = sum([face_emotion.get(e, 0) for e in anxiety_emotions])
        audio_anxiety = sum([audio_emotion.get(e, 0) for e in anxiety_emotions])
        
        anxiety_score = (face_anxiety + audio_anxiety) / 2
        return float(min(1.0, anxiety_score))
    
    def _compute_gaze_stability(self, gaze_data: List[Dict]) -> float:
        """Compute gaze stability (0-1, higher = more stable)"""
        if not gaze_data:
            return 0.5
        
        gaze_classes = [g.get('gaze_class', 'offscreen') for g in gaze_data]
        center_ratio = sum([1 for g in gaze_classes if g == 'center']) / len(gaze_classes)
        
        return float(center_ratio)
    
    def _get_dominant_gaze_pattern(self, gaze_data: List[Dict]) -> str:
        """Get dominant gaze pattern in window"""
        if not gaze_data:
            return "unknown"
        
        gaze_classes = [g.get('gaze_class', 'offscreen') for g in gaze_data]
        from collections import Counter
        most_common = Counter(gaze_classes).most_common(1)
        return most_common[0][0] if most_common else "unknown"
    
    def _compute_behavioral_risk(self, emotional_dissonance, cognitive_load, stress_level, 
                                 gaze_stability, lip_sync_score) -> float:
        """
        Compute composite behavioral risk score (0-1)
        Higher = more suspicious behavior
        """
        risk_factors = []
        
        # High emotional dissonance
        risk_factors.append(emotional_dissonance * 0.3)
        
        # High cognitive load
        risk_factors.append(cognitive_load * 0.2)
        
        # High stress
        risk_factors.append(stress_level * 0.2)
        
        # Low gaze stability
        risk_factors.append((1.0 - gaze_stability) * 0.2)
        
        # Poor lip sync
        if lip_sync_score is not None:
            # Higher deviation = higher risk
            normalized_lip_risk = min(1.0, lip_sync_score / 2.0)  # Normalize
            risk_factors.append(normalized_lip_risk * 0.1)
        
        risk_score = sum(risk_factors) / len(risk_factors) if risk_factors else 0.5
        return float(min(1.0, risk_score))


