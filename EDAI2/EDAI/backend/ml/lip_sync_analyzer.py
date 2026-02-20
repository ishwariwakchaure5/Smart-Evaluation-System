"""
Voice-Face Synchronization Integrity Check using DTW (Dynamic Time Warping)
"""
import numpy as np
from dtaidistance import dtw
import cv2
from typing import List, Dict
import logging
from .gaze_tracker import GazeTracker

logger = logging.getLogger(__name__)

class LipSyncAnalyzer:
    def __init__(self):
        """Initialize lip-sync analyzer"""
        self.gaze_tracker = GazeTracker()
        logger.info("LipSyncAnalyzer initialized")
    
    def analyze_lip_sync(self, 
                        video_frames: List[np.ndarray],
                        frame_timestamps: List[float],
                        phoneme_timings: List[Dict],
                        audio_duration: float) -> Dict:
        """
        Analyze lip-sync integrity using DTW
        Args:
            video_frames: List of video frames (BGR)
            frame_timestamps: Timestamps for each frame
            phoneme_timings: List of {"phoneme": str, "time": float}
            audio_duration: Total audio duration
        Returns:
            dict with sync_deviation, authenticity_score, playback_probability, sync_quality
        """
        try:
            # Extract lip movement features from video
            lip_features = self._extract_lip_features(video_frames, frame_timestamps)
            
            if not lip_features or len(lip_features) == 0:
                return self._empty_result()
            
            # Extract phoneme features from audio
            phoneme_features = self._extract_phoneme_features(phoneme_timings, audio_duration)
            
            if not phoneme_features or len(phoneme_features) == 0:
                return self._empty_result()
            
            # Align using DTW
            sync_deviation = self._compute_dtw_alignment(lip_features, phoneme_features)
            
            # Compute authenticity metrics
            authenticity_score = self._compute_authenticity_score(sync_deviation)
            playback_probability = self._compute_playback_probability(sync_deviation, lip_features, phoneme_features)
            sync_quality = self._classify_sync_quality(sync_deviation)
            
            return {
                "sync_deviation": float(sync_deviation),
                "authenticity_score": float(authenticity_score),
                "playback_probability": float(playback_probability),
                "sync_quality": sync_quality
            }
        except Exception as e:
            logger.error(f"Error in lip-sync analysis: {str(e)}")
            return self._empty_result()
    
    def _extract_lip_features(self, video_frames: List[np.ndarray], frame_timestamps: List[float]) -> np.ndarray:
        """
        Extract lip movement features from video frames
        Returns: Array of lip movement intensity over time
        """
        try:
            lip_features = []
            
            for frame in video_frames:
                # Extract lip landmarks
                lip_landmarks = self.gaze_tracker.extract_lip_landmarks(frame)
                
                if lip_landmarks is not None and len(lip_landmarks) > 0:
                    # Compute lip opening (vertical distance)
                    top_lip = lip_landmarks[0] if len(lip_landmarks) > 0 else None
                    bottom_lip = lip_landmarks[6] if len(lip_landmarks) > 6 else None
                    
                    if top_lip is not None and bottom_lip is not None:
                        opening = np.linalg.norm(np.array(top_lip) - np.array(bottom_lip))
                    else:
                        opening = 0.0
                    
                    # Compute lip width (horizontal distance)
                    left_corner = lip_landmarks[0] if len(lip_landmarks) > 0 else None
                    right_corner = lip_landmarks[6] if len(lip_landmarks) > 6 else None
                    
                    if left_corner is not None and right_corner is not None:
                        width = np.linalg.norm(np.array(left_corner) - np.array(right_corner))
                    else:
                        width = 0.0
                    
                    # Feature vector: [opening, width, movement_velocity]
                    lip_features.append([opening, width, 0.0])  # Velocity computed later
                else:
                    lip_features.append([0.0, 0.0, 0.0])
            
            # Compute movement velocity
            lip_array = np.array(lip_features)
            if len(lip_array) > 1:
                velocities = np.diff(lip_array[:, 0])  # Change in opening
                lip_array[1:, 2] = velocities
                lip_array[0, 2] = 0.0
            
            return lip_array
        except Exception as e:
            logger.error(f"Error extracting lip features: {str(e)}")
            return np.array([])
    
    def _extract_phoneme_features(self, phoneme_timings: List[Dict], audio_duration: float) -> np.ndarray:
        """
        Extract phoneme-based features from audio
        Returns: Array of phoneme intensity/activity over time
        """
        try:
            if not phoneme_timings:
                return np.array([])
            
            # Create time bins (e.g., 0.1 second intervals)
            bin_size = 0.1
            num_bins = int(audio_duration / bin_size) + 1
            phoneme_features = np.zeros((num_bins, 3))
            
            for i, phoneme in enumerate(phoneme_timings):
                time = phoneme.get('time', 0)
                bin_idx = int(time / bin_size)
                
                if bin_idx < num_bins:
                    # Feature: phoneme presence, intensity (simplified), type
                    phoneme_features[bin_idx, 0] = 1.0  # Presence
                    phoneme_features[bin_idx, 1] = 1.0  # Intensity (simplified)
                    # Phoneme type encoding (simplified - use proper phoneme classification)
                    phoneme_type = hash(phoneme.get('phoneme', '')) % 10 / 10.0
                    phoneme_features[bin_idx, 2] = phoneme_type
            
            return phoneme_features
        except Exception as e:
            logger.error(f"Error extracting phoneme features: {str(e)}")
            return np.array([])
    
    def _compute_dtw_alignment(self, lip_features: np.ndarray, phoneme_features: np.ndarray) -> float:
        """
        Compute DTW alignment distance between lip movements and phonemes
        Returns: Normalized deviation score
        """
        try:
            if len(lip_features) == 0 or len(phoneme_features) == 0:
                return 1.0
            
            # Normalize features
            lip_norm = self._normalize_features(lip_features)
            phoneme_norm = self._normalize_features(phoneme_features)
            
            # Compute DTW distance
            # Use first feature dimension (lip opening vs phoneme presence)
            lip_seq = lip_norm[:, 0] if lip_norm.shape[1] > 0 else lip_norm.flatten()
            phoneme_seq = phoneme_norm[:, 0] if phoneme_norm.shape[1] > 0 else phoneme_norm.flatten()
            
            # Ensure sequences are not empty
            if len(lip_seq) == 0 or len(phoneme_seq) == 0:
                return 1.0
            
            # Compute DTW distance
            distance = dtw.distance(lip_seq, phoneme_seq)
            
            # Normalize by sequence length
            max_len = max(len(lip_seq), len(phoneme_seq))
            normalized_distance = distance / max_len if max_len > 0 else 1.0
            
            return float(normalized_distance)
        except Exception as e:
            logger.error(f"Error computing DTW alignment: {str(e)}")
            return 1.0
    
    def _normalize_features(self, features: np.ndarray) -> np.ndarray:
        """Normalize feature array"""
        if len(features) == 0:
            return features
        
        # Normalize each column
        normalized = features.copy()
        for i in range(features.shape[1]):
            col = features[:, i]
            if np.std(col) > 0:
                normalized[:, i] = (col - np.mean(col)) / np.std(col)
            else:
                normalized[:, i] = col
        
        return normalized
    
    def _compute_authenticity_score(self, sync_deviation: float) -> float:
        """
        Compute authenticity score from sync deviation
        Lower deviation = higher authenticity
        Returns: 0-1 score (1 = authentic)
        """
        # Inverse relationship: lower deviation = higher authenticity
        authenticity = max(0.0, 1.0 - sync_deviation)
        return float(authenticity)
    
    def _compute_playback_probability(self, sync_deviation: float, 
                                     lip_features: np.ndarray, 
                                     phoneme_features: np.ndarray) -> float:
        """
        Compute probability of playback/deepfake
        Higher deviation and anomalies = higher probability
        """
        # Base probability from deviation
        base_prob = min(1.0, sync_deviation * 2.0)
        
        # Check for anomalies (e.g., sudden jumps, unnatural patterns)
        anomaly_score = 0.0
        if len(lip_features) > 1:
            lip_changes = np.diff(lip_features[:, 0])
            if len(lip_changes) > 0:
                # High variance in lip movement = anomaly
                variance = np.var(lip_changes)
                anomaly_score = min(1.0, variance / 10.0)
        
        playback_prob = (base_prob * 0.7 + anomaly_score * 0.3)
        return float(min(1.0, playback_prob))
    
    def _classify_sync_quality(self, sync_deviation: float) -> str:
        """Classify sync quality based on deviation"""
        if sync_deviation < 0.2:
            return "good"
        elif sync_deviation < 0.5:
            return "moderate"
        else:
            return "poor"
    
    def _empty_result(self) -> Dict:
        """Return empty result structure"""
        return {
            "sync_deviation": 1.0,
            "authenticity_score": 0.0,
            "playback_probability": 1.0,
            "sync_quality": "poor"
        }


