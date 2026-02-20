"""
Sample data for testing the benchmark report generator
"""

import numpy as np


def sample_session_metrics():
    """Sample session-level metrics"""
    return {
        'avg_dissonance': 0.342,
        'max_dissonance': 0.756,
        'gaze_stability_index': 0.823,
        'lip_sync_integrity': 0.891,
        'authenticity_score': 0.856,
        'cheating_risk_score': 0.144
    }


def sample_model_metrics():
    """Sample model accuracy metrics"""
    return {
        'emotion_accuracy': 0.91,
        'gaze_accuracy': 0.87,
        'audio_emotion_accuracy': 0.83,
        'lip_sync_deviation_mean': 0.15,
        'lip_sync_deviation_std': 0.08
    }


def sample_stress_test():
    """Sample stress testing results"""
    # Generate realistic latency samples
    latency_samples = np.random.normal(150, 30, 100)
    latency_samples = np.clip(latency_samples, 50, 500)
    
    # Generate CPU usage samples
    cpu_samples = 60 + 15 * np.sin(np.linspace(0, 4*np.pi, 100)) + np.random.normal(0, 5, 100)
    cpu_samples = np.clip(cpu_samples, 20, 95)
    
    # Generate FPS samples
    fps_samples = 28 - 3 * np.sin(np.linspace(0, 2*np.pi, 100)) + np.random.normal(0, 1, 100)
    fps_samples = np.clip(fps_samples, 20, 30)
    fps_drops = np.sum(fps_samples < 24)
    
    return {
        'avg_latency': 152.3,
        'max_latency': 487.6,
        'avg_chunk_upload_time': 2.34,
        'fps_drops': fps_drops,
        'cpu_usage': 62.5,
        'memory_usage': 1247.8,
        'latency_samples': latency_samples.tolist(),
        'cpu_samples': cpu_samples.tolist(),
        'fps_samples': fps_samples.tolist()
    }


def sample_dissonance():
    """Sample emotional dissonance data"""
    # Generate beta distribution (skewed towards lower values)
    dissonance = np.random.beta(2, 5, 1000)
    return dissonance.tolist()


def sample_lip_sync():
    """Sample lip-sync deviation data (ground_truth, predicted)"""
    # Generate ground truth values
    ground_truth = np.random.uniform(0, 0.5, 200)
    
    # Generate predictions with some error
    predicted = ground_truth + np.random.normal(0, 0.05, 200)
    predicted = np.clip(predicted, 0, 1)
    
    # Create list of tuples
    return list(zip(ground_truth.tolist(), predicted.tolist()))


def sample_false_positive_rates():
    """Sample false positive rates by category"""
    return {
        'Multi-face Detection': 0.05,
        'Gaze Instability': 0.08,
        'Lip-sync Mismatch': 0.12,
        'Dissonance Spikes': 0.15,
        'Face Absence': 0.03,
        'Audio Silence': 0.06,
        'Environment Anomaly': 0.04
    }


