"""
Audio Emotion & Prosody Analysis using Librosa
"""
import librosa
import numpy as np
import soundfile as sf
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class AudioAnalyzer:
    def __init__(self, sample_rate=22050, n_mfcc=13):
        """
        Initialize audio analyzer
        Args:
            sample_rate: Target sample rate for audio processing
            n_mfcc: Number of MFCC coefficients
        """
        self.sample_rate = sample_rate
        self.n_mfcc = n_mfcc
        logger.info("AudioAnalyzer initialized")
    
    def analyze_audio_window(self, audio_path: str, start_time: float = 0, duration: float = None) -> dict:
        """
        Analyze audio window for emotion and prosody features
        Args:
            audio_path: Path to audio file
            start_time: Start time in seconds
            duration: Duration in seconds (None = entire file)
        Returns:
            dict with emotion_vector, prosody_features, audio_quality, speech_detected
        """
        try:
            # Load audio
            y, sr = librosa.load(audio_path, sr=self.sample_rate, offset=start_time, duration=duration)
            
            if len(y) == 0:
                return self._empty_result()
            
            # Extract prosody features
            prosody_features = self._extract_prosody_features(y, sr)
            
            # Predict audio emotion (simplified - in production, use trained model)
            emotion_vector = self._predict_audio_emotion(prosody_features)
            
            # Audio quality assessment
            audio_quality = self._assess_audio_quality(y, sr)
            
            # Speech detection
            speech_detected = self._detect_speech(y, sr)
            
            return {
                "emotion_vector": emotion_vector,
                "prosody_features": prosody_features,
                "audio_quality": audio_quality,
                "speech_detected": speech_detected
            }
        except Exception as e:
            logger.error(f"Error in audio analysis: {str(e)}")
            return self._empty_result()
    
    def _extract_prosody_features(self, y: np.ndarray, sr: int) -> dict:
        """Extract prosody features from audio signal"""
        try:
            # MFCC (Mel-frequency cepstral coefficients)
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc)
            mfcc_mean = np.mean(mfcc, axis=1).tolist()
            
            # Zero Crossing Rate
            zcr = float(np.mean(librosa.feature.zero_crossing_rate(y)[0]))
            
            # RMS Energy
            rms = float(np.mean(librosa.feature.rms(y=y)[0]))
            
            # Spectral Centroid
            spectral_centroid = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)[0]))
            
            # Spectral Rolloff
            spectral_rolloff = float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr)[0]))
            
            # Pitch (using autocorrelation)
            pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            pitch = float(np.mean(pitch_values)) if pitch_values else 0.0
            
            return {
                "mfcc": mfcc_mean,
                "zcr": zcr,
                "rms": rms,
                "spectral_centroid": spectral_centroid,
                "spectral_rolloff": spectral_rolloff,
                "pitch": pitch
            }
        except Exception as e:
            logger.error(f"Error extracting prosody features: {str(e)}")
            return {
                "mfcc": [0.0] * self.n_mfcc,
                "zcr": 0.0,
                "rms": 0.0,
                "spectral_centroid": 0.0,
                "spectral_rolloff": 0.0,
                "pitch": 0.0
            }
    
    def _predict_audio_emotion(self, prosody_features: dict) -> dict:
        """
        Predict emotion from audio prosody features
        Note: This is a simplified heuristic. In production, use a trained ML model.
        """
        mfcc = prosody_features.get("mfcc", [])
        zcr = prosody_features.get("zcr", 0)
        rms = prosody_features.get("rms", 0)
        pitch = prosody_features.get("pitch", 0)
        
        # Heuristic-based emotion prediction (replace with trained model)
        # Higher pitch + high RMS = excitement/happiness
        # Low pitch + low RMS = sadness
        # High ZCR = nervousness/anxiety
        
        emotion_scores = {
            "happy": 0.2,
            "sad": 0.2,
            "angry": 0.2,
            "neutral": 0.2,
            "fear": 0.1,
            "surprise": 0.1
        }
        
        # Adjust based on features
        if pitch > 200 and rms > 0.1:
            emotion_scores["happy"] += 0.3
            emotion_scores["neutral"] -= 0.1
        elif pitch < 150 and rms < 0.05:
            emotion_scores["sad"] += 0.3
            emotion_scores["neutral"] -= 0.1
        
        if zcr > 0.1:
            emotion_scores["fear"] += 0.2
            emotion_scores["anxiety"] = emotion_scores.get("anxiety", 0.0) + 0.2
        
        # Normalize
        total = sum(emotion_scores.values())
        if total > 0:
            emotion_vector = {k: v / total for k, v in emotion_scores.items()}
        else:
            emotion_vector = emotion_scores
        
        return emotion_vector
    
    def _assess_audio_quality(self, y: np.ndarray, sr: int) -> float:
        """Assess audio quality (0-1 score)"""
        try:
            # Simple quality metrics
            snr = np.mean(np.abs(y)) / (np.std(y) + 1e-10)
            quality = min(1.0, snr / 10.0)  # Normalize to 0-1
            return float(quality)
        except:
            return 0.5
    
    def _detect_speech(self, y: np.ndarray, sr: int) -> bool:
        """Detect if audio contains speech"""
        try:
            # Simple energy-based speech detection
            rms = librosa.feature.rms(y=y)[0]
            mean_rms = np.mean(rms)
            return mean_rms > 0.01  # Threshold for speech
        except:
            return False
    
    def _empty_result(self) -> dict:
        """Return empty result structure"""
        return {
            "emotion_vector": {},
            "prosody_features": {
                "mfcc": [0.0] * self.n_mfcc,
                "zcr": 0.0,
                "rms": 0.0,
                "spectral_centroid": 0.0,
                "spectral_rolloff": 0.0,
                "pitch": 0.0
            },
            "audio_quality": 0.0,
            "speech_detected": False
        }
    
    def extract_phoneme_timings(self, audio_path: str, start_time: float = 0, duration: float = None) -> List[dict]:
        """
        Extract phoneme timings using onset detection
        Args:
            audio_path: Path to audio file
            start_time: Start time in seconds
            duration: Duration in seconds
        Returns:
            List of {"phoneme": str, "time": float} (simplified - use proper ASR in production)
        """
        try:
            y, sr = librosa.load(audio_path, sr=self.sample_rate, offset=start_time, duration=duration)
            
            # Detect onsets (simplified phoneme detection)
            onsets = librosa.onset.onset_detect(y=y, sr=sr, units='time')
            
            # Convert to phoneme-like structure
            phoneme_timings = []
            for i, onset_time in enumerate(onsets):
                phoneme_timings.append({
                    "phoneme": f"phoneme_{i}",  # In production, use ASR for actual phonemes
                    "time": float(onset_time)
                })
            
            return phoneme_timings
        except Exception as e:
            logger.error(f"Error extracting phoneme timings: {str(e)}")
            return []


