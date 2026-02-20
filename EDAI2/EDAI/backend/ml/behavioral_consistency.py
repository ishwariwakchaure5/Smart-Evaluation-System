"""
Behavioral Consistency Score
Measures how stable and consistent a candidate's behavior is across the interview
"""
import numpy as np
from typing import List, Dict, Tuple
from scipy import stats, signal
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

class BehavioralConsistencyAnalyzer:
    def __init__(self, segment_count=5):
        """
        Initialize behavioral consistency analyzer
        Args:
            segment_count: Number of segments to divide interview into
        """
        self.segment_count = segment_count
        logger.info(f"BehavioralConsistencyAnalyzer initialized with {segment_count} segments")
    
    def compute_consistency_score(self,
                                  fusion_results: List[Dict],
                                  face_emotions: List[Dict],
                                  gaze_data: List[Dict],
                                  audio_emotions: List[Dict]) -> Dict:
        """
        Compute comprehensive behavioral consistency score
        Returns: Dict with overall score, segment analysis, and consistency metrics
        """
        try:
            if not fusion_results or len(fusion_results) < self.segment_count:
                return self._empty_result()
            
            # Divide data into temporal segments
            segments = self._create_segments(fusion_results, face_emotions, gaze_data, audio_emotions)
            
            # Analyze consistency across different behavioral dimensions
            emotional_consistency = self._analyze_emotional_consistency(segments)
            stress_consistency = self._analyze_stress_consistency(segments)
            gaze_consistency = self._analyze_gaze_consistency(segments)
            cognitive_consistency = self._analyze_cognitive_consistency(segments)
            behavioral_risk_consistency = self._analyze_behavioral_risk_consistency(segments)
            
            # Compute overall consistency score (0-100, higher = more consistent)
            overall_score = self._compute_overall_consistency({
                'emotional': emotional_consistency['score'],
                'stress': stress_consistency['score'],
                'gaze': gaze_consistency['score'],
                'cognitive': cognitive_consistency['score'],
                'behavioral_risk': behavioral_risk_consistency['score']
            })
            
            # Determine consistency level
            consistency_level = self._determine_consistency_level(overall_score)
            
            # Identify inconsistent segments
            inconsistent_segments = self._identify_inconsistent_segments(segments)
            
            # Generate insights
            insights = self._generate_consistency_insights(
                overall_score,
                emotional_consistency,
                stress_consistency,
                gaze_consistency,
                cognitive_consistency,
                behavioral_risk_consistency,
                inconsistent_segments
            )
            
            return {
                'behavioral_consistency_score': float(overall_score),
                'consistency_level': consistency_level,
                'component_scores': {
                    'emotional_consistency': float(emotional_consistency['score']),
                    'stress_consistency': float(stress_consistency['score']),
                    'gaze_consistency': float(gaze_consistency['score']),
                    'cognitive_consistency': float(cognitive_consistency['score']),
                    'behavioral_risk_consistency': float(behavioral_risk_consistency['score'])
                },
                'segment_analysis': {
                    'total_segments': len(segments),
                    'segment_metrics': [self._summarize_segment(seg) for seg in segments],
                    'inconsistent_segments': inconsistent_segments
                },
                'variability_metrics': {
                    'emotional_variance': float(emotional_consistency.get('variance', 0)),
                    'stress_variance': float(stress_consistency.get('variance', 0)),
                    'gaze_variance': float(gaze_consistency.get('variance', 0)),
                    'cognitive_variance': float(cognitive_consistency.get('variance', 0))
                },
                'trend_analysis': self._analyze_trends(segments),
                'insights': insights,
                'interpretation': self._interpret_score(overall_score)
            }
        
        except Exception as e:
            logger.error(f"Error computing behavioral consistency: {str(e)}")
            return self._empty_result()
    
    def _create_segments(self, fusion_results, face_emotions, gaze_data, audio_emotions):
        """Divide interview into temporal segments"""
        if not fusion_results:
            return []
        
        total_duration = fusion_results[-1].get('timestamp', 0) - fusion_results[0].get('timestamp', 0)
        segment_duration = total_duration / self.segment_count
        start_time = fusion_results[0].get('timestamp', 0)
        
        segments = []
        for i in range(self.segment_count):
            segment_start = start_time + i * segment_duration
            segment_end = segment_start + segment_duration
            
            # Filter data for this segment
            seg_fusion = [f for f in fusion_results 
                         if segment_start <= f.get('timestamp', 0) < segment_end]
            seg_face = [f for f in face_emotions 
                       if segment_start <= f.get('timestamp', 0) < segment_end]
            seg_gaze = [g for g in gaze_data 
                       if segment_start <= g.get('timestamp', 0) < segment_end]
            seg_audio = [a for a in audio_emotions 
                        if segment_start <= a.get('timestamp', 0) < segment_end]
            
            if seg_fusion:  # Only add if there's data
                segments.append({
                    'segment_id': i,
                    'start_time': segment_start,
                    'end_time': segment_end,
                    'duration': segment_duration,
                    'fusion_results': seg_fusion,
                    'face_emotions': seg_face,
                    'gaze_data': seg_gaze,
                    'audio_emotions': seg_audio
                })
        
        return segments
    
    def _analyze_emotional_consistency(self, segments: List[Dict]) -> Dict:
        """Analyze consistency of emotional states across segments"""
        if not segments:
            return {'score': 50.0, 'variance': 0.0}
        
        # Calculate average emotional dissonance per segment
        segment_dissonances = []
        for seg in segments:
            fusion = seg['fusion_results']
            if fusion:
                avg_dissonance = np.mean([f.get('emotional_dissonance', 0) for f in fusion])
                segment_dissonances.append(avg_dissonance)
        
        if not segment_dissonances:
            return {'score': 50.0, 'variance': 0.0}
        
        # Calculate variance (lower variance = more consistent)
        variance = np.var(segment_dissonances)
        
        # Convert to consistency score (0-100, higher = more consistent)
        # Low variance = high consistency
        consistency_score = max(0, 100 - (variance * 200))
        
        return {
            'score': float(consistency_score),
            'variance': float(variance),
            'segment_values': segment_dissonances
        }
    
    def _analyze_stress_consistency(self, segments: List[Dict]) -> Dict:
        """Analyze consistency of stress levels across segments"""
        if not segments:
            return {'score': 50.0, 'variance': 0.0}
        
        segment_stress = []
        for seg in segments:
            fusion = seg['fusion_results']
            if fusion:
                avg_stress = np.mean([f.get('stress_level', 0) for f in fusion])
                segment_stress.append(avg_stress)
        
        if not segment_stress:
            return {'score': 50.0, 'variance': 0.0}
        
        variance = np.var(segment_stress)
        consistency_score = max(0, 100 - (variance * 200))
        
        return {
            'score': float(consistency_score),
            'variance': float(variance),
            'segment_values': segment_stress
        }
    
    def _analyze_gaze_consistency(self, segments: List[Dict]) -> Dict:
        """Analyze consistency of gaze patterns across segments"""
        if not segments:
            return {'score': 50.0, 'variance': 0.0}
        
        segment_gaze_stability = []
        for seg in segments:
            gaze = seg['gaze_data']
            if gaze:
                # Calculate gaze stability (% of center gaze)
                center_count = sum(1 for g in gaze if g.get('gaze_class') == 'center')
                stability = center_count / len(gaze) if gaze else 0
                segment_gaze_stability.append(stability)
        
        if not segment_gaze_stability:
            return {'score': 50.0, 'variance': 0.0}
        
        variance = np.var(segment_gaze_stability)
        consistency_score = max(0, 100 - (variance * 200))
        
        return {
            'score': float(consistency_score),
            'variance': float(variance),
            'segment_values': segment_gaze_stability
        }
    
    def _analyze_cognitive_consistency(self, segments: List[Dict]) -> Dict:
        """Analyze consistency of cognitive load across segments"""
        if not segments:
            return {'score': 50.0, 'variance': 0.0}
        
        segment_cognitive = []
        for seg in segments:
            fusion = seg['fusion_results']
            if fusion:
                avg_cognitive = np.mean([f.get('cognitive_load', 0) for f in fusion])
                segment_cognitive.append(avg_cognitive)
        
        if not segment_cognitive:
            return {'score': 50.0, 'variance': 0.0}
        
        variance = np.var(segment_cognitive)
        consistency_score = max(0, 100 - (variance * 200))
        
        return {
            'score': float(consistency_score),
            'variance': float(variance),
            'segment_values': segment_cognitive
        }
    
    def _analyze_behavioral_risk_consistency(self, segments: List[Dict]) -> Dict:
        """Analyze consistency of behavioral risk across segments"""
        if not segments:
            return {'score': 50.0, 'variance': 0.0}
        
        segment_risk = []
        for seg in segments:
            fusion = seg['fusion_results']
            if fusion:
                avg_risk = np.mean([f.get('behavioral_risk', 0) for f in fusion])
                segment_risk.append(avg_risk)
        
        if not segment_risk:
            return {'score': 50.0, 'variance': 0.0}
        
        variance = np.var(segment_risk)
        consistency_score = max(0, 100 - (variance * 200))
        
        return {
            'score': float(consistency_score),
            'variance': float(variance),
            'segment_values': segment_risk
        }
    
    def _compute_overall_consistency(self, component_scores: Dict) -> float:
        """Compute weighted overall consistency score"""
        weights = {
            'emotional': 0.25,
            'stress': 0.20,
            'gaze': 0.20,
            'cognitive': 0.20,
            'behavioral_risk': 0.15
        }
        
        weighted_sum = sum(component_scores.get(k, 50) * weights.get(k, 0) 
                          for k in weights.keys())
        
        return min(100.0, max(0.0, weighted_sum))
    
    def _determine_consistency_level(self, score: float) -> str:
        """Determine consistency level from score"""
        if score >= 80:
            return 'highly_consistent'
        elif score >= 60:
            return 'consistent'
        elif score >= 40:
            return 'moderately_consistent'
        elif score >= 20:
            return 'inconsistent'
        else:
            return 'highly_inconsistent'
    
    def _identify_inconsistent_segments(self, segments: List[Dict]) -> List[Dict]:
        """Identify segments with unusual behavior"""
        inconsistent = []
        
        # Calculate overall metrics for comparison
        all_stress = []
        all_dissonance = []
        
        for seg in segments:
            fusion = seg['fusion_results']
            if fusion:
                all_stress.extend([f.get('stress_level', 0) for f in fusion])
                all_dissonance.extend([f.get('emotional_dissonance', 0) for f in fusion])
        
        if not all_stress or not all_dissonance:
            return []
        
        overall_stress_mean = np.mean(all_stress)
        overall_stress_std = np.std(all_stress)
        overall_dissonance_mean = np.mean(all_dissonance)
        overall_dissonance_std = np.std(all_dissonance)
        
        # Check each segment
        for seg in segments:
            fusion = seg['fusion_results']
            if not fusion:
                continue
            
            seg_stress = np.mean([f.get('stress_level', 0) for f in fusion])
            seg_dissonance = np.mean([f.get('emotional_dissonance', 0) for f in fusion])
            
            # Check if segment is significantly different
            stress_z = abs((seg_stress - overall_stress_mean) / overall_stress_std) if overall_stress_std > 0 else 0
            dissonance_z = abs((seg_dissonance - overall_dissonance_mean) / overall_dissonance_std) if overall_dissonance_std > 0 else 0
            
            if stress_z > 2 or dissonance_z > 2:
                inconsistent.append({
                    'segment_id': seg['segment_id'],
                    'start_time': seg['start_time'],
                    'end_time': seg['end_time'],
                    'stress_deviation': float(stress_z),
                    'dissonance_deviation': float(dissonance_z),
                    'reason': self._explain_inconsistency(stress_z, dissonance_z)
                })
        
        return inconsistent
    
    def _explain_inconsistency(self, stress_z: float, dissonance_z: float) -> str:
        """Explain why a segment is inconsistent"""
        reasons = []
        if stress_z > 2:
            reasons.append(f"Unusual stress level (z-score: {stress_z:.2f})")
        if dissonance_z > 2:
            reasons.append(f"Unusual emotional dissonance (z-score: {dissonance_z:.2f})")
        return "; ".join(reasons)
    
    def _summarize_segment(self, segment: Dict) -> Dict:
        """Create summary of segment metrics"""
        fusion = segment['fusion_results']
        
        if not fusion:
            return {
                'segment_id': segment['segment_id'],
                'start_time': segment['start_time'],
                'end_time': segment['end_time'],
                'metrics': {}
            }
        
        return {
            'segment_id': segment['segment_id'],
            'start_time': segment['start_time'],
            'end_time': segment['end_time'],
            'metrics': {
                'avg_stress': float(np.mean([f.get('stress_level', 0) for f in fusion])),
                'avg_dissonance': float(np.mean([f.get('emotional_dissonance', 0) for f in fusion])),
                'avg_cognitive_load': float(np.mean([f.get('cognitive_load', 0) for f in fusion])),
                'avg_behavioral_risk': float(np.mean([f.get('behavioral_risk', 0) for f in fusion]))
            }
        }
    
    def _analyze_trends(self, segments: List[Dict]) -> Dict:
        """Analyze behavioral trends across segments"""
        if len(segments) < 3:
            return {'trend': 'insufficient_data'}
        
        # Extract metrics over time
        stress_trend = []
        dissonance_trend = []
        
        for seg in segments:
            fusion = seg['fusion_results']
            if fusion:
                stress_trend.append(np.mean([f.get('stress_level', 0) for f in fusion]))
                dissonance_trend.append(np.mean([f.get('emotional_dissonance', 0) for f in fusion]))
        
        if not stress_trend or not dissonance_trend:
            return {'trend': 'no_data'}
        
        # Calculate linear regression slope
        x = np.arange(len(stress_trend))
        stress_slope, _ = np.polyfit(x, stress_trend, 1) if len(stress_trend) > 1 else (0, 0)
        dissonance_slope, _ = np.polyfit(x, dissonance_trend, 1) if len(dissonance_trend) > 1 else (0, 0)
        
        # Determine trend direction
        stress_direction = 'increasing' if stress_slope > 0.05 else ('decreasing' if stress_slope < -0.05 else 'stable')
        dissonance_direction = 'increasing' if dissonance_slope > 0.05 else ('decreasing' if dissonance_slope < -0.05 else 'stable')
        
        return {
            'stress_trend': stress_direction,
            'stress_slope': float(stress_slope),
            'dissonance_trend': dissonance_direction,
            'dissonance_slope': float(dissonance_slope),
            'overall_trend': self._interpret_trends(stress_direction, dissonance_direction)
        }
    
    def _interpret_trends(self, stress_trend: str, dissonance_trend: str) -> str:
        """Interpret combined trends"""
        if stress_trend == 'increasing' and dissonance_trend == 'increasing':
            return 'deteriorating_behavior'
        elif stress_trend == 'decreasing' and dissonance_trend == 'decreasing':
            return 'improving_behavior'
        elif stress_trend == 'stable' and dissonance_trend == 'stable':
            return 'stable_behavior'
        else:
            return 'mixed_behavior'
    
    def _generate_consistency_insights(self, overall_score, emotional, stress, 
                                      gaze, cognitive, behavioral_risk, inconsistent_segments) -> List[str]:
        """Generate human-readable insights"""
        insights = []
        
        # Overall assessment
        if overall_score >= 80:
            insights.append("✅ Highly consistent behavior throughout the interview")
            insights.append("Candidate maintained stable emotional and behavioral patterns")
        elif overall_score >= 60:
            insights.append("✅ Generally consistent behavior with minor variations")
            insights.append("Behavior patterns are within normal range")
        elif overall_score >= 40:
            insights.append("⚠️ Moderately consistent behavior with some notable variations")
            insights.append("Some behavioral inconsistencies detected")
        else:
            insights.append("❌ Inconsistent behavior detected across interview")
            insights.append("Significant behavioral variations require review")
        
        # Component-specific insights
        if emotional['score'] < 50:
            insights.append(f"⚠️ Emotional inconsistency detected (variance: {emotional['variance']:.3f})")
        
        if stress['score'] < 50:
            insights.append(f"⚠️ Stress levels varied significantly (variance: {stress['variance']:.3f})")
        
        if gaze['score'] < 50:
            insights.append(f"⚠️ Gaze patterns were inconsistent (variance: {gaze['variance']:.3f})")
        
        if cognitive['score'] < 50:
            insights.append(f"⚠️ Cognitive load fluctuated notably (variance: {cognitive['variance']:.3f})")
        
        # Inconsistent segments
        if inconsistent_segments:
            insights.append(f"🔍 {len(inconsistent_segments)} segment(s) showed unusual behavior")
            for seg in inconsistent_segments[:3]:  # Show first 3
                insights.append(f"   - Segment {seg['segment_id']} ({seg['start_time']:.1f}s - {seg['end_time']:.1f}s): {seg['reason']}")
        
        return insights
    
    def _interpret_score(self, score: float) -> str:
        """Provide interpretation of consistency score"""
        if score >= 80:
            return "Excellent behavioral consistency. Candidate maintained stable patterns throughout, indicating authentic and natural behavior."
        elif score >= 60:
            return "Good behavioral consistency. Minor variations are normal and expected in interview settings."
        elif score >= 40:
            return "Moderate behavioral consistency. Some variations detected that may warrant review of specific segments."
        elif score >= 20:
            return "Low behavioral consistency. Significant variations suggest possible stress, discomfort, or inconsistent responses."
        else:
            return "Very low behavioral consistency. Major behavioral shifts detected. Recommend detailed review and possible follow-up."
    
    def _empty_result(self) -> Dict:
        """Return empty result structure"""
        return {
            'behavioral_consistency_score': 0.0,
            'consistency_level': 'unknown',
            'component_scores': {},
            'segment_analysis': {},
            'variability_metrics': {},
            'trend_analysis': {},
            'insights': ['Insufficient data for consistency analysis'],
            'interpretation': 'Unable to compute consistency score'
        }
