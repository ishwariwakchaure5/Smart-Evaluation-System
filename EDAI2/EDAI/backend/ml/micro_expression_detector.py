"""
Micro-expression Burst Detection
Detects rapid emotional changes and micro-expression patterns without full micro-expression models
"""
import numpy as np
from typing import List, Dict, Tuple
from collections import Counter, deque
import logging

logger = logging.getLogger(__name__)

class MicroExpressionDetector:
    def __init__(self, window_size=5, burst_threshold=3):
        """
        Initialize micro-expression detector
        Args:
            window_size: Number of frames to analyze for bursts
            burst_threshold: Minimum emotion changes to qualify as burst
        """
        self.window_size = window_size
        self.burst_threshold = burst_threshold
        logger.info(f"MicroExpressionDetector initialized (window={window_size}, threshold={burst_threshold})")
    
    def detect_micro_bursts(self,
                           face_emotions: List[Dict],
                           audio_emotions: List[Dict] = None) -> Dict:
        """
        Detect micro-expression bursts and rapid emotional changes
        Returns: Dict with burst events, statistics, and analysis
        """
        try:
            if not face_emotions or len(face_emotions) < self.window_size:
                return self._empty_result()
            
            # Detect different types of bursts
            emotion_bursts = self._detect_emotion_bursts(face_emotions)
            intensity_bursts = self._detect_intensity_bursts(face_emotions)
            transition_bursts = self._detect_rapid_transitions(face_emotions)
            suppression_events = self._detect_emotion_suppression(face_emotions)
            
            # If audio available, detect audio-visual mismatches
            av_mismatches = []
            if audio_emotions:
                av_mismatches = self._detect_av_micro_mismatches(face_emotions, audio_emotions)
            
            # Analyze burst patterns
            burst_patterns = self._analyze_burst_patterns(emotion_bursts, intensity_bursts, transition_bursts)
            
            # Calculate burst frequency
            burst_frequency = self._calculate_burst_frequency(
                emotion_bursts, intensity_bursts, transition_bursts, face_emotions
            )
            
            # Identify high-risk periods
            high_risk_periods = self._identify_high_risk_periods(
                emotion_bursts, intensity_bursts, transition_bursts, suppression_events
            )
            
            # Generate insights
            insights = self._generate_burst_insights(
                emotion_bursts, intensity_bursts, transition_bursts,
                suppression_events, av_mismatches, burst_frequency
            )
            
            # All detected events
            all_events = (
                emotion_bursts +
                intensity_bursts +
                transition_bursts +
                suppression_events +
                av_mismatches
            )
            
            # Sort by timestamp
            all_events.sort(key=lambda x: x.get('timestamp', 0))
            
            return {
                'total_bursts': len(all_events),
                'burst_frequency': float(burst_frequency),
                'burst_types': {
                    'emotion_bursts': len(emotion_bursts),
                    'intensity_bursts': len(intensity_bursts),
                    'transition_bursts': len(transition_bursts),
                    'suppression_events': len(suppression_events),
                    'av_mismatches': len(av_mismatches)
                },
                'detected_events': all_events,
                'burst_patterns': burst_patterns,
                'high_risk_periods': high_risk_periods,
                'statistics': self._compute_statistics(all_events),
                'insights': insights,
                'risk_assessment': self._assess_burst_risk(burst_frequency, all_events)
            }
        
        except Exception as e:
            logger.error(f"Error detecting micro-bursts: {str(e)}")
            return self._empty_result()
    
    def _detect_emotion_bursts(self, face_emotions: List[Dict]) -> List[Dict]:
        """Detect rapid changes in dominant emotions"""
        bursts = []
        
        for i in range(len(face_emotions) - self.window_size):
            window = face_emotions[i:i + self.window_size]
            
            # Get dominant emotions in window
            emotions = [e.get('dominant_emotion', 'neutral') for e in window 
                       if e.get('face_detected', False)]
            
            if not emotions:
                continue
            
            # Count unique emotions
            unique_emotions = len(set(emotions))
            
            # Burst detected if many different emotions in short window
            if unique_emotions >= self.burst_threshold:
                timestamp = window[0].get('timestamp', 0)
                
                # Calculate emotion change rate
                emotion_changes = sum(1 for j in range(len(emotions)-1) 
                                    if emotions[j] != emotions[j+1])
                change_rate = emotion_changes / len(emotions) if emotions else 0
                
                bursts.append({
                    'type': 'emotion_burst',
                    'timestamp': timestamp,
                    'duration': window[-1].get('timestamp', 0) - timestamp,
                    'unique_emotions': unique_emotions,
                    'emotions_sequence': emotions,
                    'change_rate': float(change_rate),
                    'severity': 'high' if unique_emotions >= self.burst_threshold + 1 else 'medium',
                    'description': f'Rapid emotion changes: {unique_emotions} emotions in {self.window_size} frames'
                })
        
        return bursts
    
    def _detect_intensity_bursts(self, face_emotions: List[Dict]) -> List[Dict]:
        """Detect sudden changes in emotion intensity/confidence"""
        bursts = []
        
        for i in range(len(face_emotions) - 1):
            curr = face_emotions[i]
            next_frame = face_emotions[i + 1]
            
            if not curr.get('face_detected') or not next_frame.get('face_detected'):
                continue
            
            curr_confidence = curr.get('confidence', 0)
            next_confidence = next_frame.get('confidence', 0)
            
            # Detect sudden intensity changes
            intensity_change = abs(next_confidence - curr_confidence)
            
            if intensity_change > 0.4:  # Significant change
                timestamp = curr.get('timestamp', 0)
                
                bursts.append({
                    'type': 'intensity_burst',
                    'timestamp': timestamp,
                    'intensity_change': float(intensity_change),
                    'from_emotion': curr.get('dominant_emotion', 'unknown'),
                    'to_emotion': next_frame.get('dominant_emotion', 'unknown'),
                    'from_confidence': float(curr_confidence),
                    'to_confidence': float(next_confidence),
                    'severity': 'high' if intensity_change > 0.6 else 'medium',
                    'description': f'Sudden intensity change: {intensity_change:.2f}'
                })
        
        return bursts
    
    def _detect_rapid_transitions(self, face_emotions: List[Dict]) -> List[Dict]:
        """Detect rapid back-and-forth emotion transitions"""
        bursts = []
        
        for i in range(len(face_emotions) - 3):
            window = face_emotions[i:i + 4]
            
            emotions = [e.get('dominant_emotion', 'neutral') for e in window 
                       if e.get('face_detected', False)]
            
            if len(emotions) < 4:
                continue
            
            # Check for A-B-A pattern (rapid transition back)
            if emotions[0] == emotions[2] and emotions[1] != emotions[0]:
                timestamp = window[0].get('timestamp', 0)
                
                bursts.append({
                    'type': 'rapid_transition',
                    'timestamp': timestamp,
                    'pattern': f'{emotions[0]}-{emotions[1]}-{emotions[2]}',
                    'base_emotion': emotions[0],
                    'transition_emotion': emotions[1],
                    'severity': 'medium',
                    'description': f'Rapid transition: {emotions[0]} → {emotions[1]} → {emotions[0]}'
                })
        
        return bursts
    
    def _detect_emotion_suppression(self, face_emotions: List[Dict]) -> List[Dict]:
        """Detect potential emotion suppression (sudden neutral after strong emotion)"""
        suppressions = []
        
        for i in range(len(face_emotions) - 1):
            curr = face_emotions[i]
            next_frame = face_emotions[i + 1]
            
            if not curr.get('face_detected') or not next_frame.get('face_detected'):
                continue
            
            curr_emotion = curr.get('dominant_emotion', 'neutral')
            next_emotion = next_frame.get('dominant_emotion', 'neutral')
            curr_confidence = curr.get('confidence', 0)
            
            # Strong emotion suddenly becomes neutral
            if (curr_emotion in ['angry', 'fear', 'sad', 'surprise'] and 
                curr_confidence > 0.6 and 
                next_emotion == 'neutral'):
                
                timestamp = curr.get('timestamp', 0)
                
                suppressions.append({
                    'type': 'emotion_suppression',
                    'timestamp': timestamp,
                    'suppressed_emotion': curr_emotion,
                    'confidence': float(curr_confidence),
                    'severity': 'medium',
                    'description': f'Possible emotion suppression: {curr_emotion} → neutral'
                })
        
        return suppressions
    
    def _detect_av_micro_mismatches(self, face_emotions: List[Dict], 
                                   audio_emotions: List[Dict]) -> List[Dict]:
        """Detect micro-mismatches between face and audio emotions"""
        mismatches = []
        
        # Align face and audio by timestamp
        for face in face_emotions:
            if not face.get('face_detected'):
                continue
            
            face_time = face.get('timestamp', 0)
            face_emotion = face.get('dominant_emotion', 'neutral')
            
            # Find closest audio emotion
            closest_audio = min(audio_emotions, 
                              key=lambda a: abs(a.get('timestamp', 0) - face_time),
                              default=None)
            
            if not closest_audio:
                continue
            
            audio_emotion = closest_audio.get('dominant_emotion', 'neutral')
            
            # Check for contradictory emotions
            contradictions = {
                'happy': ['sad', 'angry', 'fear'],
                'sad': ['happy'],
                'angry': ['happy'],
                'fear': ['happy']
            }
            
            if audio_emotion in contradictions.get(face_emotion, []):
                mismatches.append({
                    'type': 'av_micro_mismatch',
                    'timestamp': face_time,
                    'face_emotion': face_emotion,
                    'audio_emotion': audio_emotion,
                    'severity': 'high',
                    'description': f'Face-audio mismatch: face={face_emotion}, audio={audio_emotion}'
                })
        
        return mismatches
    
    def _analyze_burst_patterns(self, emotion_bursts, intensity_bursts, transition_bursts) -> Dict:
        """Analyze patterns in detected bursts"""
        all_bursts = emotion_bursts + intensity_bursts + transition_bursts
        
        if not all_bursts:
            return {'pattern': 'no_bursts'}
        
        # Analyze temporal distribution
        timestamps = [b.get('timestamp', 0) for b in all_bursts]
        
        if len(timestamps) < 2:
            return {'pattern': 'isolated_bursts', 'count': len(timestamps)}
        
        # Calculate inter-burst intervals
        intervals = np.diff(sorted(timestamps))
        avg_interval = np.mean(intervals) if len(intervals) > 0 else 0
        
        # Determine pattern
        if avg_interval < 10:  # Bursts within 10 seconds
            pattern = 'clustered_bursts'
        elif avg_interval < 30:
            pattern = 'frequent_bursts'
        else:
            pattern = 'sporadic_bursts'
        
        return {
            'pattern': pattern,
            'total_bursts': len(all_bursts),
            'avg_interval': float(avg_interval),
            'min_interval': float(np.min(intervals)) if len(intervals) > 0 else 0,
            'max_interval': float(np.max(intervals)) if len(intervals) > 0 else 0
        }
    
    def _calculate_burst_frequency(self, emotion_bursts, intensity_bursts, 
                                   transition_bursts, face_emotions) -> float:
        """Calculate bursts per minute"""
        if not face_emotions:
            return 0.0
        
        total_bursts = len(emotion_bursts) + len(intensity_bursts) + len(transition_bursts)
        
        # Calculate duration
        start_time = face_emotions[0].get('timestamp', 0)
        end_time = face_emotions[-1].get('timestamp', 0)
        duration_minutes = (end_time - start_time) / 60.0
        
        if duration_minutes == 0:
            return 0.0
        
        return total_bursts / duration_minutes
    
    def _identify_high_risk_periods(self, emotion_bursts, intensity_bursts, 
                                   transition_bursts, suppression_events) -> List[Dict]:
        """Identify time periods with high burst activity"""
        all_events = emotion_bursts + intensity_bursts + transition_bursts + suppression_events
        
        if not all_events:
            return []
        
        # Group events into 30-second windows
        window_duration = 30.0
        event_times = [e.get('timestamp', 0) for e in all_events]
        
        if not event_times:
            return []
        
        min_time = min(event_times)
        max_time = max(event_times)
        
        high_risk = []
        current_time = min_time
        
        while current_time < max_time:
            window_end = current_time + window_duration
            
            # Count events in this window
            events_in_window = [e for e in all_events 
                               if current_time <= e.get('timestamp', 0) < window_end]
            
            # High risk if 3+ events in 30 seconds
            if len(events_in_window) >= 3:
                high_risk.append({
                    'start_time': current_time,
                    'end_time': window_end,
                    'event_count': len(events_in_window),
                    'severity': 'high' if len(events_in_window) >= 5 else 'medium',
                    'description': f'{len(events_in_window)} micro-bursts in 30 seconds'
                })
            
            current_time += window_duration / 2  # 50% overlap
        
        return high_risk
    
    def _compute_statistics(self, all_events: List[Dict]) -> Dict:
        """Compute statistical summary of bursts"""
        if not all_events:
            return {}
        
        # Count by type
        type_counts = Counter([e.get('type') for e in all_events])
        
        # Count by severity
        severity_counts = Counter([e.get('severity') for e in all_events])
        
        return {
            'total_events': len(all_events),
            'by_type': dict(type_counts),
            'by_severity': dict(severity_counts),
            'high_severity_count': severity_counts.get('high', 0),
            'medium_severity_count': severity_counts.get('medium', 0)
        }
    
    def _generate_burst_insights(self, emotion_bursts, intensity_bursts, 
                                transition_bursts, suppression_events, 
                                av_mismatches, burst_frequency) -> List[str]:
        """Generate human-readable insights"""
        insights = []
        
        total_bursts = (len(emotion_bursts) + len(intensity_bursts) + 
                       len(transition_bursts) + len(suppression_events))
        
        # Overall assessment
        if total_bursts == 0:
            insights.append("✅ No micro-expression bursts detected")
            insights.append("Emotional expressions appear stable and natural")
        elif burst_frequency < 1.0:
            insights.append("✅ Low burst frequency - normal emotional variation")
            insights.append(f"Detected {total_bursts} micro-bursts ({burst_frequency:.2f} per minute)")
        elif burst_frequency < 3.0:
            insights.append("⚠️ Moderate burst frequency detected")
            insights.append(f"{total_bursts} micro-bursts ({burst_frequency:.2f} per minute)")
        else:
            insights.append("❌ High burst frequency - unusual emotional instability")
            insights.append(f"{total_bursts} micro-bursts ({burst_frequency:.2f} per minute)")
        
        # Specific insights
        if len(emotion_bursts) > 5:
            insights.append(f"⚠️ {len(emotion_bursts)} rapid emotion changes detected")
        
        if len(intensity_bursts) > 5:
            insights.append(f"⚠️ {len(intensity_bursts)} sudden intensity changes detected")
        
        if len(suppression_events) > 3:
            insights.append(f"🔍 {len(suppression_events)} possible emotion suppression events")
        
        if len(av_mismatches) > 5:
            insights.append(f"⚠️ {len(av_mismatches)} face-audio emotion mismatches")
        
        return insights
    
    def _assess_burst_risk(self, burst_frequency: float, all_events: List[Dict]) -> Dict:
        """Assess risk level based on burst patterns"""
        high_severity = sum(1 for e in all_events if e.get('severity') == 'high')
        
        if burst_frequency < 1.0 and high_severity < 3:
            risk_level = 'low'
            risk_score = 20
        elif burst_frequency < 3.0 and high_severity < 5:
            risk_level = 'medium'
            risk_score = 50
        elif burst_frequency < 5.0 or high_severity < 10:
            risk_level = 'high'
            risk_score = 75
        else:
            risk_level = 'critical'
            risk_score = 90
        
        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'interpretation': self._interpret_risk(risk_level, burst_frequency)
        }
    
    def _interpret_risk(self, risk_level: str, frequency: float) -> str:
        """Interpret risk level"""
        if risk_level == 'low':
            return "Normal emotional variation. No concerns detected."
        elif risk_level == 'medium':
            return f"Moderate micro-expression activity ({frequency:.1f}/min). May indicate stress or nervousness."
        elif risk_level == 'high':
            return f"High micro-expression activity ({frequency:.1f}/min). Possible emotional instability or deception indicators."
        else:
            return f"Critical micro-expression activity ({frequency:.1f}/min). Significant emotional instability detected. Recommend detailed review."
    
    def _empty_result(self) -> Dict:
        """Return empty result structure"""
        return {
            'total_bursts': 0,
            'burst_frequency': 0.0,
            'burst_types': {},
            'detected_events': [],
            'burst_patterns': {},
            'high_risk_periods': [],
            'statistics': {},
            'insights': ['Insufficient data for micro-burst analysis'],
            'risk_assessment': {'risk_level': 'unknown', 'risk_score': 0}
        }
