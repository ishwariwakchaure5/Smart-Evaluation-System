"""
Facial Emotion Detection using DeepFace/FER
"""
import cv2
import numpy as np
from deepface import DeepFace
import logging

logger = logging.getLogger(__name__)

# Try to import FER, but make it optional
try:
    from fer import FER as FERDetector
    FER_AVAILABLE = True
except ImportError:
    FER_AVAILABLE = False
    logger.warning("FER module not available, using DeepFace only")

class EmotionDetector:
    def __init__(self, backend='deepface'):
        """
        Initialize emotion detector
        Args:
            backend: 'deepface' or 'fer'
        """
        self.backend = backend
        if backend == 'fer' and FER_AVAILABLE:
            self.fer_detector = FERDetector(mtcnn=True)
        elif backend == 'fer' and not FER_AVAILABLE:
            logger.warning("FER not available, falling back to DeepFace")
            self.backend = 'deepface'
        logger.info(f"EmotionDetector initialized with backend: {self.backend}")
    
    def detect_emotions(self, frame: np.ndarray) -> dict:
        """
        Detect emotions in a frame
        Args:
            frame: BGR image array
        Returns:
            dict with emotion_vector, dominant_emotion, confidence, face_detected, face_count, bbox
        """
        try:
            if self.backend == 'deepface':
                return self._detect_deepface(frame)
            else:
                return self._detect_fer(frame)
        except Exception as e:
            logger.error(f"Error in emotion detection: {str(e)}")
            return {
                "emotion_vector": {},
                "dominant_emotion": "unknown",
                "confidence": 0.0,
                "face_detected": False,
                "face_count": 0,
                "bbox": None
            }
    
    def _detect_deepface(self, frame: np.ndarray) -> dict:
        """Detect emotions using DeepFace"""
        try:
            # DeepFace can detect multiple faces
            results = DeepFace.analyze(
                frame,
                actions=['emotion'],
                enforce_detection=False,
                silent=True
            )
            
            # Handle both single and multiple face results
            if isinstance(results, list):
                faces = results
            else:
                faces = [results]
            
            if not faces or len(faces) == 0:
                return {
                    "emotion_vector": {},
                    "dominant_emotion": "unknown",
                    "confidence": 0.0,
                    "face_detected": False,
                    "face_count": 0,
                    "bbox": None
                }
            
            # Use the first (largest) face for primary emotion
            primary_face = faces[0]
            emotion_dict = primary_face.get('emotion', {})
            
            # Normalize emotion values
            total = sum(emotion_dict.values())
            if total > 0:
                emotion_vector = {k: v / total for k, v in emotion_dict.items()}
            else:
                emotion_vector = emotion_dict
            
            dominant_emotion = max(emotion_vector.items(), key=lambda x: x[1])[0] if emotion_vector else "unknown"
            confidence = emotion_vector.get(dominant_emotion, 0.0)
            
            # Extract bounding box if available
            bbox = None
            if 'region' in primary_face:
                region = primary_face['region']
                bbox = [region.get('x', 0), region.get('y', 0), 
                       region.get('w', 0), region.get('h', 0)]
            
            return {
                "emotion_vector": emotion_vector,
                "dominant_emotion": dominant_emotion,
                "confidence": confidence,
                "face_detected": True,
                "face_count": len(faces),
                "bbox": bbox
            }
        except Exception as e:
            logger.error(f"DeepFace detection error: {str(e)}")
            return {
                "emotion_vector": {},
                "dominant_emotion": "unknown",
                "confidence": 0.0,
                "face_detected": False,
                "face_count": 0,
                "bbox": None
            }
    
    def _detect_fer(self, frame: np.ndarray) -> dict:
        """Detect emotions using FER"""
        try:
            emotions = self.fer_detector.detect_emotions(frame)
            
            if not emotions or len(emotions) == 0:
                return {
                    "emotion_vector": {},
                    "dominant_emotion": "unknown",
                    "confidence": 0.0,
                    "face_detected": False,
                    "face_count": 0,
                    "bbox": None
                }
            
            # Use the first (largest) face
            primary_face = emotions[0]
            emotion_dict = primary_face.get('emotions', {})
            
            # Normalize
            total = sum(emotion_dict.values())
            if total > 0:
                emotion_vector = {k: v / total for k, v in emotion_dict.items()}
            else:
                emotion_vector = emotion_dict
            
            dominant_emotion = max(emotion_vector.items(), key=lambda x: x[1])[0] if emotion_vector else "unknown"
            confidence = emotion_vector.get(dominant_emotion, 0.0)
            
            # Extract bounding box
            bbox = primary_face.get('box', None)
            if bbox:
                bbox = [bbox[0], bbox[1], bbox[2], bbox[3]]
            
            return {
                "emotion_vector": emotion_vector,
                "dominant_emotion": dominant_emotion,
                "confidence": confidence,
                "face_detected": True,
                "face_count": len(emotions),
                "bbox": bbox
            }
        except Exception as e:
            logger.error(f"FER detection error: {str(e)}")
            return {
                "emotion_vector": {},
                "dominant_emotion": "unknown",
                "confidence": 0.0,
                "face_detected": False,
                "face_count": 0,
                "bbox": None
            }


