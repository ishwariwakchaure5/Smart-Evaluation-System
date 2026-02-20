"""
Gaze Tracking and Head Pose Estimation using Mediapipe
"""
import cv2
import numpy as np
import mediapipe as mp
import logging

logger = logging.getLogger(__name__)

class GazeTracker:
    def __init__(self):
        """Initialize Mediapipe FaceMesh for gaze tracking"""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        logger.info("GazeTracker initialized")
    
    def track_gaze(self, frame: np.ndarray) -> dict:
        """
        Track gaze direction and head pose
        Args:
            frame: BGR image array
        Returns:
            dict with gaze_class, gaze_confidence, head_pose, landmarks, face_detected
        """
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_frame)
            
            if not results.multi_face_landmarks:
                return {
                    "gaze_class": "offscreen",
                    "gaze_confidence": 0.0,
                    "head_pose": {"pitch": 0.0, "yaw": 0.0, "roll": 0.0},
                    "landmarks": None,
                    "face_detected": False
                }
            
            # Get first face landmarks
            face_landmarks = results.multi_face_landmarks[0]
            
            # Extract landmarks
            landmarks = self._extract_landmarks(face_landmarks, frame.shape)
            
            # Estimate head pose
            head_pose = self._estimate_head_pose(landmarks, frame.shape)
            
            # Classify gaze direction
            gaze_class, gaze_confidence = self._classify_gaze(head_pose, landmarks)
            
            return {
                "gaze_class": gaze_class,
                "gaze_confidence": gaze_confidence,
                "head_pose": head_pose,
                "landmarks": landmarks.tolist() if landmarks is not None else None,
                "face_detected": True
            }
        except Exception as e:
            logger.error(f"Error in gaze tracking: {str(e)}")
            return {
                "gaze_class": "offscreen",
                "gaze_confidence": 0.0,
                "head_pose": {"pitch": 0.0, "yaw": 0.0, "roll": 0.0},
                "landmarks": None,
                "face_detected": False
            }
    
    def _extract_landmarks(self, face_landmarks, frame_shape) -> np.ndarray:
        """Extract 2D landmark coordinates"""
        h, w = frame_shape[:2]
        landmarks = []
        for landmark in face_landmarks.landmark:
            x = landmark.x * w
            y = landmark.y * h
            landmarks.append([x, y])
        return np.array(landmarks)
    
    def _estimate_head_pose(self, landmarks: np.ndarray, frame_shape) -> dict:
        """
        Estimate head pose (pitch, yaw, roll) from landmarks
        Simplified implementation - in production, use 3D model fitting
        """
        try:
            # Key facial landmarks for pose estimation
            # Nose tip, chin, left/right eye corners, etc.
            h, w = frame_shape[:2]
            
            # Use nose tip and face center for pitch
            nose_tip = landmarks[1] if len(landmarks) > 1 else landmarks[0]
            face_center = np.mean(landmarks, axis=0)
            
            # Calculate pitch (vertical rotation)
            pitch = np.arctan2(nose_tip[1] - face_center[1], 1.0) * 180 / np.pi
            
            # Calculate yaw (horizontal rotation) - simplified
            left_eye = landmarks[33] if len(landmarks) > 33 else landmarks[0]
            right_eye = landmarks[263] if len(landmarks) > 263 else landmarks[0]
            eye_center = (left_eye + right_eye) / 2
            yaw = np.arctan2(eye_center[0] - face_center[0], 1.0) * 180 / np.pi
            
            # Calculate roll (tilt)
            roll = np.arctan2(right_eye[1] - left_eye[1], right_eye[0] - left_eye[0]) * 180 / np.pi
            
            return {
                "pitch": float(pitch),
                "yaw": float(yaw),
                "roll": float(roll)
            }
        except Exception as e:
            logger.error(f"Error estimating head pose: {str(e)}")
            return {"pitch": 0.0, "yaw": 0.0, "roll": 0.0}
    
    def _classify_gaze(self, head_pose: dict, landmarks: np.ndarray) -> tuple:
        """
        Classify gaze direction based on head pose
        Returns: (gaze_class, confidence)
        """
        pitch = head_pose.get("pitch", 0.0)
        yaw = head_pose.get("yaw", 0.0)
        
        # Thresholds (in degrees)
        PITCH_THRESHOLD = 15
        YAW_THRESHOLD = 20
        
        # Classify based on head pose
        if abs(pitch) < 10 and abs(yaw) < 10:
            return ("center", 0.9)
        elif yaw < -YAW_THRESHOLD:
            return ("left", 0.8)
        elif yaw > YAW_THRESHOLD:
            return ("right", 0.8)
        elif pitch < -PITCH_THRESHOLD:
            return ("up", 0.8)
        elif pitch > PITCH_THRESHOLD:
            return ("down", 0.8)
        else:
            return ("center", 0.7)
    
    def extract_lip_landmarks(self, frame: np.ndarray) -> np.ndarray:
        """
        Extract lip region landmarks for lip-sync analysis
        Returns: Array of lip landmark coordinates
        """
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_frame)
            
            if not results.multi_face_landmarks:
                return None
            
            face_landmarks = results.multi_face_landmarks[0]
            h, w = frame.shape[:2]
            
            # Lip landmarks (Mediapipe indices for lips)
            lip_indices = [61, 146, 91, 181, 84, 17, 314, 405, 320, 307, 375, 321, 308, 324, 318]
            lip_landmarks = []
            
            for idx in lip_indices:
                if idx < len(face_landmarks.landmark):
                    landmark = face_landmarks.landmark[idx]
                    lip_landmarks.append([landmark.x * w, landmark.y * h])
            
            return np.array(lip_landmarks) if lip_landmarks else None
        except Exception as e:
            logger.error(f"Error extracting lip landmarks: {str(e)}")
            return None


