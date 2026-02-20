"""
Comprehensive Dishonesty/Anomaly Index Detector
Not a lie detector - but an anomaly detector that identifies suspicious behavioral patterns
"""
import numpy as np
from typing import List, Dict, Tuple
from scipy import signal, stats
from collections import Counter
import logging

logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self, sensitivity='medium'):
        """
        Initialize anomaly detector
        Args:
            sensitivity: 'low', 'medium', 'high' - detection sensitivity
        """
        self.sensitivity = sensitivity
        self.thresholds = {
            'low': {'std_multiplier': 3.0, 'min_duration': 5.0},
            'medium': {'std_multiplier': 2.5, 'min_duration': 3.0},
            'high': {'std_multiplier': 2.0, 'min_duration': 2.0}
        }
        logger.info(f"AnomalyDetector initialized with sensitivity: {sensitivity}")
    
    def compute_dishonesty_index(self, 
                                 fusion_results: List[Dict],
                                 gaze_data: List[Dict],
                                 face_emotions: List[Dict],
                                 audio_emotions: List[Dict],
                                 integrity_flags: List[Dict]) -> Dict:
        """
        Compute comprehensive dishonesty/anomaly index
        Returns: Dict with overall index, component scores, and detected anomalies
        """
        try:
            if not fusion_results:
                return self._empty_result()
            
            # Component 1: Emotional Inconsistency Score
            emotional_inconsistency = self._detect_emotional_inconsistency(fusion_results)
            
            # Component 2: Behavioral Pattern Anomalies
            behavioral_anomalies = self._detect_behavioral_anomalies(fusion_results)
            
            # Component 3: Gaze Pattern Anomalies
            gaze_anomalies = self._detect_gaze_anomalies(gaze_data)
            
            # Component 4: Stress Spike Detection
            stress_spikes = self._detect_stress_spikes(fusion_results)
            
            # Component 5: Micro-behavior Bursts
            micro_bursts = self._detect_micro_behavior_bursts(face_emotions, audio_emotions)
            
            # Component 6: Temporal Consistency
            temporal_anomalies = self._detect_temporal_inconsistencies(fusion_results)
            
            # Component 7: Multi-modal Synchronization Issues
            sync_issues = self._detect_synchronization_issues(fusion_results)
            
            # Component 8: Integrity Flag Analysis
            flag_score = self._analyze_integrity_flags(integrity_flags)
            
            # Compute weighted dishonesty index (0-100)
            dishonesty_index = self._compute_weighted_index({
                'emotional_inconsistency': emotional_inconsistency['score'],
                'behavioral_anomalies': behavioral_anomalies['score'],
                'gaze_anomalies': gaze_anomalies['score'],
                'stress_spikes': stress_spikes['score'],
                'micro_bursts': micro_bursts['score'],
                'temporal_anomalies': temporal_anomalies['score'],
                'sync_issues': sync_issues['score'],
                'integrity_flags': flag_score['score']
            })
            
            # Aggregate all detected anomalies
            all_anomalies = (
                emotional_inconsistency['anomalies'] +
                behavioral_anomalies['anomalies'] +
                gaze_anomalies['anomalies'] +
                stress_spikes['anomalies'] +
                micro_bursts['anomalies'] +
                temporal_anomalies['anomalies'] +
                sync_issues['anomalies'] +
                flag_score['anomalies']
            )
            
            # Sort by severity and timestamp
            all_anomalies.sort(key=lambda x: (
                {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}.get(x.get('severity', 'low'), 4),
                x.get('timestamp', 0)
            ))
            
            # Determine risk level
            risk_level = self._determine_risk_level(dishonesty_index)
            
            return {
                'dishonesty_index': float(dishonesty_index),
                'risk_level': risk_level,
                'component_scores': {
                    'emotional_inconsistency': float(emotional_inconsistency['score']),
                    'behavioral_anomalies': float(behavioral_anomalies['score']),
                    'gaze_anomalies': float(gaze_anomalies['score']),
                    'stress_spikes': float(stress_spikes['score']),
                    'micro_bursts': float(micro_bursts['score']),
                    'temporal_anomalies': float(temporal_anomalies['score']),
                    'sync_issues': float(sync_issues['score']),
                    'integrity_flags': float(flag_score['score'])
                },
                'anomalies': all_anomalies,
                'anomaly_count': len(all_anomalies),
                'critical_anomalies': sum(1 for a in all_anomalies if a.get('severity') == 'critical'),
                'high_anomalies': sum(1 for a in all_anomalies if a.get('severity') == 'high'),
                'recommendations': self._generate_recommendations(dishonesty_index, all_anomalies)
            }
        
        except Exception as e:
            logger.error(f"Error computing dishonesty index: {str(e)}")
            return self._empty_result()
    
    def _detect_emotional_inconsistency(self, fusion_results: List[Dict]) -> Dict:
        """Detect inconsistencies in emotional expression"""
        anomalies = []
        scores = []
        
        for result in fusion_results:
            dissonance = result.get('emotional_dissonance', 0)
            timestamp = result.get('timestamp', 0)
            
            # High dissonance indicates emotional inconsistency
            if dissonance > 0.6:
                severity = 'high' if dissonance > 0.8 else 'medium'
                anomalies.append({
                    'type': 'emotional_inconsistency',
                    'timestamp': timestamp,
                    'value': dissonance,
                    'severity': severity,
                    'description': f'Face and voice emotions mismatched (dissonance: {dissonance:.2f})'
                })
            
            scores.append(dissonance)
        
        avg_score = np.mean(scores) if scores else 0
        return {
            'score': float(avg_score * 100),
            'anomalies': anomalies
        }
    
    def _detect_behavioral_anomalies(self, fusion_results: List[Dict]) -> Dict:
        """Detect anomalous behavioral patterns using statistical methods"""
        anomalies = []
        
        if len(fusion_results) < 5:
            return {'score': 0.0, 'anomalies': []}
        
        # Extract behavioral metrics
        behavioral_risk = [f.get('behavioral_risk', 0) for f in fusion_results]
        cognitive_load = [f.get('cognitive_load', 0) for f in fusion_results]
        
        # Statistical anomaly detection (Z-score method)
        risk_mean = np.mean(behavioral_risk)
        risk_std = np.std(behavioral_risk)
        
        threshold = self.thresholds[self.sensitivity]['std_multiplier']
        
        for i, result in enumerate(fusion_results):
            risk = result.get('behavioral_risk', 0)
            timestamp = result.get('timestamp', 0)
            
            # Calculate Z-score
            if risk_std > 0:
                z_score = (risk - risk_mean) / risk_std
                
                if abs(z_score) > threshold:
                    severity = 'critical' if abs(z_score) > threshold + 1 else 'high'
                    anomalies.append({
                        'type': 'behavioral_anomaly',
                        'timestamp': timestamp,
                        'value': risk,
                        'z_score': float(z_score),
                        'severity': severity,
                        'description': f'Unusual behavioral pattern detected (risk: {risk:.2f}, z-score: {z_score:.2f})'
                    })
        
        # Score based on number and severity of anomalies
        anomaly_score = min(100, len(anomalies) * 15)
        
        return {
            'score': float(anomaly_score),
            'anomalies': anomalies
        }
    
    def _detect_gaze_anomalies(self, gaze_data: List[Dict]) -> Dict:
        """Detect suspicious gaze patterns"""
        anomalies = []
        
        if not gaze_data or len(gaze_data) < 10:
            return {'score': 0.0, 'anomalies': []}
        
        # Analyze gaze patterns in windows
        window_size = 20
        suspicious_patterns = ['offscreen', 'left', 'right', 'down']
        
        for i in range(0, len(gaze_data) - window_size, window_size // 2):
            window = gaze_data[i:i + window_size]
            gaze_classes = [g.get('gaze_class', 'center') for g in window]
            
            # Count suspicious gaze directions
            suspicious_count = sum(1 for g in gaze_classes if g in suspicious_patterns)
            suspicious_ratio = suspicious_count / len(gaze_classes)
            
            if suspicious_ratio > 0.7:  # More than 70% suspicious gaze
                timestamp = window[0].get('timestamp', 0)
                severity = 'high' if suspicious_ratio > 0.85 else 'medium'
                
                # Identify dominant suspicious pattern
                suspicious_gazes = [g for g in gaze_classes if g in suspicious_patterns]
                dominant_pattern = Counter(suspicious_gazes).most_common(1)[0][0] if suspicious_gazes else 'unknown'
                
                anomalies.append({
                    'type': 'gaze_anomaly',
                    'timestamp': timestamp,
                    'value': suspicious_ratio,
                    'severity': severity,
                    'pattern': dominant_pattern,
                    'description': f'Suspicious gaze pattern: {suspicious_ratio*100:.0f}% {dominant_pattern} gaze'
                })
        
        # Calculate overall gaze anomaly score
        total_gaze = len(gaze_data)
        offscreen_count = sum(1 for g in gaze_data if g.get('gaze_class') == 'offscreen')
        offscreen_ratio = offscreen_count / total_gaze if total_gaze > 0 else 0
        
        gaze_score = min(100, offscreen_ratio * 150 + len(anomalies) * 10)
        
        return {
            'score': float(gaze_score),
            'anomalies': anomalies
        }
    
    def _detect_stress_spikes(self, fusion_results: List[Dict]) -> Dict:
        """Detect sudden stress level spikes"""
        anomalies = []
        
        if len(fusion_results) < 3:
            return {'score': 0.0, 'anomalies': []}
        
        stress_values = [f.get('stress_level', 0) for f in fusion_results]
        
        # Detect sudden changes (derivatives)
        stress_diff = np.diff(stress_values)
        
        # Statistical threshold for spikes
        if len(stress_diff) > 0:
            diff_mean = np.mean(stress_diff)
            diff_std = np.std(stress_diff)
            
            threshold = self.thresholds[self.sensitivity]['std_multiplier']
            
            for i, diff in enumerate(stress_diff):
                if diff_std > 0 and diff > diff_mean + threshold * diff_std:
                    timestamp = fusion_results[i + 1].get('timestamp', 0)
                    stress_value = fusion_results[i + 1].get('stress_level', 0)
                    
                    severity = 'high' if diff > diff_mean + (threshold + 1) * diff_std else 'medium'
                    
                    anomalies.append({
                        'type': 'stress_spike',
                        'timestamp': timestamp,
                        'value': stress_value,
                        'spike_magnitude': float(diff),
                        'severity': severity,
                        'description': f'Sudden stress increase detected (spike: {diff:.2f})'
                    })
        
        # Score based on spike frequency and magnitude
        spike_score = min(100, len(anomalies) * 20)
        
        return {
            'score': float(spike_score),
            'anomalies': anomalies
        }
    
    def _detect_micro_behavior_bursts(self, face_emotions: List[Dict], audio_emotions: List[Dict]) -> Dict:
        """Detect rapid emotional changes (micro-expression bursts)"""
        anomalies = []
        
        if len(face_emotions) < 5:
            return {'score': 0.0, 'anomalies': []}
        
        # Analyze emotion changes in short windows
        window_size = 5  # 5 frames
        
        for i in range(len(face_emotions) - window_size):
            window = face_emotions[i:i + window_size]
            
            # Get dominant emotions in window
            emotions = [e.get('dominant_emotion', 'neutral') for e in window]
            unique_emotions = len(set(emotions))
            
            # Rapid changes indicate micro-bursts
            if unique_emotions >= 4:  # 4+ different emotions in 5 frames
                timestamp = window[0].get('timestamp', 0)
                
                anomalies.append({
                    'type': 'micro_behavior_burst',
                    'timestamp': timestamp,
                    'value': unique_emotions,
                    'severity': 'medium',
                    'emotions': emotions,
                    'description': f'Rapid emotional changes detected ({unique_emotions} emotions in {window_size} frames)'
                })
        
        burst_score = min(100, len(anomalies) * 15)
        
        return {
            'score': float(burst_score),
            'anomalies': anomalies
        }
    
    def _detect_temporal_inconsistencies(self, fusion_results: List[Dict]) -> Dict:
        """Detect temporal inconsistencies in behavior"""
        anomalies = []
        
        if len(fusion_results) < 10:
            return {'score': 0.0, 'anomalies': []}
        
        # Analyze behavioral consistency over time
        # Split into segments and compare
        segment_size = len(fusion_results) // 3
        
        segments = [
            fusion_results[:segment_size],
            fusion_results[segment_size:2*segment_size],
            fusion_results[2*segment_size:]
        ]
        
        # Calculate average metrics per segment
        segment_metrics = []
        for seg in segments:
            if seg:
                avg_dissonance = np.mean([s.get('emotional_dissonance', 0) for s in seg])
                avg_stress = np.mean([s.get('stress_level', 0) for s in seg])
                avg_risk = np.mean([s.get('behavioral_risk', 0) for s in seg])
                
                segment_metrics.append({
                    'dissonance': avg_dissonance,
                    'stress': avg_stress,
                    'risk': avg_risk
                })
        
        # Check for large variations between segments
        if len(segment_metrics) >= 2:
            for metric in ['dissonance', 'stress', 'risk']:
                values = [s[metric] for s in segment_metrics]
                variation = np.std(values)
                
                if variation > 0.3:  # High variation
                    anomalies.append({
                        'type': 'temporal_inconsistency',
                        'timestamp': fusion_results[len(fusion_results)//2].get('timestamp', 0),
                        'value': variation,
                        'severity': 'medium',
                        'metric': metric,
                        'description': f'Inconsistent {metric} across interview segments (variation: {variation:.2f})'
                    })
        
        temporal_score = min(100, len(anomalies) * 25)
        
        return {
            'score': float(temporal_score),
            'anomalies': anomalies
        }
    
    def _detect_synchronization_issues(self, fusion_results: List[Dict]) -> Dict:
        """Detect audio-visual synchronization issues"""
        anomalies = []
        
        for result in fusion_results:
            lip_sync_score = result.get('lip_sync_score')
            
            if lip_sync_score is not None and lip_sync_score > 0.5:
                timestamp = result.get('timestamp', 0)
                severity = 'critical' if lip_sync_score > 0.8 else 'high'
                
                anomalies.append({
                    'type': 'sync_issue',
                    'timestamp': timestamp,
                    'value': lip_sync_score,
                    'severity': severity,
                    'description': f'Audio-visual desynchronization detected (deviation: {lip_sync_score:.2f})'
                })
        
        sync_score = min(100, len(anomalies) * 30)
        
        return {
            'score': float(sync_score),
            'anomalies': anomalies
        }
    
    def _analyze_integrity_flags(self, integrity_flags: List[Dict]) -> Dict:
        """Analyze integrity violation flags"""
        anomalies = []
        
        if not integrity_flags:
            return {'score': 0.0, 'anomalies': []}
        
        # Count flags by severity
        severity_counts = Counter([f.get('severity', 'low') for f in integrity_flags])
        
        # Convert flags to anomalies
        for flag in integrity_flags:
            anomalies.append({
                'type': 'integrity_violation',
                'timestamp': flag.get('timestamp', 0),
                'value': 1.0,
                'severity': flag.get('severity', 'low'),
                'flag_type': flag.get('flag_type', 'unknown'),
                'description': flag.get('description', 'Integrity violation detected')
            })
        
        # Weight by severity
        flag_score = (
            severity_counts.get('critical', 0) * 40 +
            severity_counts.get('high', 0) * 25 +
            severity_counts.get('medium', 0) * 15 +
            severity_counts.get('low', 0) * 5
        )
        
        return {
            'score': float(min(100, flag_score)),
            'anomalies': anomalies
        }
    
    def _compute_weighted_index(self, component_scores: Dict) -> float:
        """Compute weighted dishonesty index from component scores"""
        weights = {
            'emotional_inconsistency': 0.15,
            'behavioral_anomalies': 0.20,
            'gaze_anomalies': 0.15,
            'stress_spikes': 0.10,
            'micro_bursts': 0.10,
            'temporal_anomalies': 0.10,
            'sync_issues': 0.10,
            'integrity_flags': 0.10
        }
        
        weighted_sum = sum(component_scores.get(k, 0) * weights.get(k, 0) for k in weights.keys())
        
        return min(100.0, weighted_sum)
    
    def _determine_risk_level(self, dishonesty_index: float) -> str:
        """Determine risk level based on dishonesty index"""
        if dishonesty_index >= 75:
            return 'critical'
        elif dishonesty_index >= 50:
            return 'high'
        elif dishonesty_index >= 25:
            return 'medium'
        else:
            return 'low'
    
    def _generate_recommendations(self, dishonesty_index: float, anomalies: List[Dict]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        if dishonesty_index < 25:
            recommendations.append("Behavior appears consistent and authentic")
            recommendations.append("No significant anomalies detected")
        elif dishonesty_index < 50:
            recommendations.append("Some behavioral inconsistencies detected")
            recommendations.append("Consider reviewing flagged timestamps")
            recommendations.append("May warrant additional verification")
        elif dishonesty_index < 75:
            recommendations.append("Multiple behavioral anomalies detected")
            recommendations.append("Recommend detailed review of session")
            recommendations.append("Consider follow-up interview or verification")
            recommendations.append("Review critical anomaly timestamps carefully")
        else:
            recommendations.append("Significant behavioral anomalies detected")
            recommendations.append("High risk of dishonest or suspicious behavior")
            recommendations.append("Strongly recommend manual review")
            recommendations.append("Consider additional verification methods")
            recommendations.append("Review all flagged incidents")
        
        # Add specific recommendations based on anomaly types
        anomaly_types = Counter([a.get('type') for a in anomalies])
        
        if anomaly_types.get('sync_issue', 0) > 2:
            recommendations.append("⚠️ Multiple audio-visual sync issues - possible pre-recorded content")
        
        if anomaly_types.get('gaze_anomaly', 0) > 3:
            recommendations.append("⚠️ Frequent off-screen gaze - possible external assistance")
        
        if anomaly_types.get('emotional_inconsistency', 0) > 5:
            recommendations.append("⚠️ High emotional inconsistency - possible deceptive behavior")
        
        return recommendations
    
    def _empty_result(self) -> Dict:
        """Return empty result structure"""
        return {
            'dishonesty_index': 0.0,
            'risk_level': 'unknown',
            'component_scores': {},
            'anomalies': [],
            'anomaly_count': 0,
            'critical_anomalies': 0,
            'high_anomalies': 0,
            'recommendations': ['Insufficient data for analysis']
        }
