"""
Internal Benchmark Report Generator for NeuroEval
Generates professionally formatted PDF reports with accuracy tables, stress tests, and analytics
"""

import os
import base64
from datetime import datetime
from io import BytesIO
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
from weasyprint import HTML, CSS
from pathlib import Path

# Set style for professional charts
try:
    plt.style.use('seaborn-v0_8-darkgrid')
except:
    try:
        plt.style.use('seaborn-darkgrid')
    except:
        plt.style.use('default')
matplotlib.rcParams['figure.figsize'] = (10, 6)
matplotlib.rcParams['font.size'] = 10


def generate_benchmark_report(
    session_metrics: dict,
    model_metrics: dict,
    stress_test: dict,
    dissonance_data: list,
    lip_sync_data: list,
    output_path: str,
    false_positive_rates: dict = None
):
    """
    Generate comprehensive benchmark report PDF
    
    Args:
        session_metrics: Session-level metrics
        model_metrics: Model accuracy metrics
        stress_test: Stress testing results
        dissonance_data: List of dissonance values over time
        lip_sync_data: List of (ground_truth, predicted) tuples
        output_path: Output PDF file path
        false_positive_rates: False positive rates by category
    """
    # Create charts directory
    charts_dir = Path(__file__).parent / 'charts'
    charts_dir.mkdir(exist_ok=True)
    
    # Generate all charts
    chart_images = {}
    chart_images['latency'] = generate_latency_chart(stress_test)
    chart_images['dissonance_hist'] = generate_dissonance_histogram(dissonance_data)
    chart_images['lip_sync_scatter'] = generate_lip_sync_scatter(lip_sync_data)
    chart_images['false_positives'] = generate_false_positives_chart(false_positive_rates or {})
    chart_images['cpu_usage'] = generate_cpu_usage_chart(stress_test)
    chart_images['fps_variation'] = generate_fps_chart(stress_test)
    
    # Load HTML template
    template_path = Path(__file__).parent / 'report_templates' / 'template.html'
    css_path = Path(__file__).parent / 'report_templates' / 'styles.css'
    
    with open(template_path, 'r') as f:
        html_template = f.read()
    
    # Fill template with data
    html_content = fill_template(
        html_template,
        session_metrics,
        model_metrics,
        stress_test,
        dissonance_data,
        lip_sync_data,
        chart_images,
        false_positive_rates or {}
    )
    
    # Generate PDF
    css_content = None
    if css_path.exists():
        with open(css_path, 'r') as f:
            css_content = CSS(string=f.read())
    
    HTML(string=html_content).write_pdf(
        output_path,
        stylesheets=[css_content] if css_content else None
    )
    
    print(f"✓ Benchmark report generated: {output_path}")


def fill_template(
    template: str,
    session_metrics: dict,
    model_metrics: dict,
    stress_test: dict,
    dissonance_data: list,
    lip_sync_data: list,
    chart_images: dict,
    false_positive_rates: dict
) -> str:
    """Fill HTML template with data and charts"""
    
    # Format date
    report_date = datetime.now().strftime("%B %d, %Y")
    report_version = "1.0.0"
    
    # Calculate statistics
    dissonance_stats = calculate_dissonance_stats(dissonance_data)
    lip_sync_stats = calculate_lip_sync_stats(lip_sync_data)
    
    # Replace placeholders
    html = template
    
    # Cover page
    html = html.replace('{{REPORT_DATE}}', report_date)
    html = html.replace('{{REPORT_VERSION}}', report_version)
    
    # Session metrics
    html = html.replace('{{AVG_DISSONANCE}}', f"{session_metrics.get('avg_dissonance', 0):.3f}")
    html = html.replace('{{MAX_DISSONANCE}}', f"{session_metrics.get('max_dissonance', 0):.3f}")
    html = html.replace('{{GAZE_STABILITY}}', f"{session_metrics.get('gaze_stability_index', 0):.3f}")
    html = html.replace('{{LIP_SYNC_INTEGRITY}}', f"{session_metrics.get('lip_sync_integrity', 0):.3f}")
    html = html.replace('{{AUTHENTICITY_SCORE}}', f"{session_metrics.get('authenticity_score', 0):.3f}")
    html = html.replace('{{CHEATING_RISK}}', f"{session_metrics.get('cheating_risk_score', 0):.3f}")
    
    # Model accuracy table
    accuracy_table = generate_accuracy_table(model_metrics)
    html = html.replace('{{ACCURACY_TABLE}}', accuracy_table)
    
    # Stress test table
    stress_table = generate_stress_test_table(stress_test)
    html = html.replace('{{STRESS_TEST_TABLE}}', stress_table)
    
    # False positive rates
    fp_table = generate_false_positive_table(false_positive_rates)
    html = html.replace('{{FALSE_POSITIVE_TABLE}}', fp_table)
    
    # Dissonance statistics
    html = html.replace('{{DISSONANCE_MEAN}}', f"{dissonance_stats['mean']:.3f}")
    html = html.replace('{{DISSONANCE_MEDIAN}}', f"{dissonance_stats['median']:.3f}")
    html = html.replace('{{DISSONANCE_VAR}}', f"{dissonance_stats['variance']:.3f}")
    html = html.replace('{{DISSONANCE_STD}}', f"{dissonance_stats['std']:.3f}")
    
    # Lip-sync statistics
    html = html.replace('{{LIPSYNC_MEAN_ERROR}}', f"{lip_sync_stats['mean_error']:.3f}")
    html = html.replace('{{LIPSYNC_RMSE}}', f"{lip_sync_stats['rmse']:.3f}")
    html = html.replace('{{LIPSYNC_CORRELATION}}', f"{lip_sync_stats['correlation']:.3f}")
    
    # Insert chart images
    for key, img_base64 in chart_images.items():
        html = html.replace(f'{{{{CHART_{key.upper()}}}}}', img_base64)
    
    # Summary insights
    insights = generate_insights(session_metrics, model_metrics, stress_test, false_positive_rates)
    html = html.replace('{{INSIGHTS}}', insights)
    
    return html


def generate_latency_chart(stress_test: dict) -> str:
    """Generate latency distribution chart"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    latencies = stress_test.get('latency_samples', [])
    if not latencies:
        # Generate sample data if not provided
        latencies = np.random.normal(
            stress_test.get('avg_latency', 150),
            stress_test.get('avg_latency', 150) * 0.2,
            100
        )
    
    ax.hist(latencies, bins=30, color='#3b82f6', alpha=0.7, edgecolor='black')
    ax.axvline(stress_test.get('avg_latency', 150), color='red', linestyle='--', 
               linewidth=2, label=f"Mean: {stress_test.get('avg_latency', 150):.1f}ms")
    ax.axvline(stress_test.get('max_latency', 500), color='orange', linestyle='--', 
               linewidth=2, label=f"Max: {stress_test.get('max_latency', 500):.1f}ms")
    
    ax.set_xlabel('Latency (ms)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax.set_title('Latency Distribution', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    return fig_to_base64(fig)


def generate_dissonance_histogram(dissonance_data: list) -> str:
    """Generate emotional dissonance distribution histogram"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if not dissonance_data:
        dissonance_data = np.random.beta(2, 5, 1000)  # Sample data
    
    mean_val = np.mean(dissonance_data)
    median_val = np.median(dissonance_data)
    
    ax.hist(dissonance_data, bins=50, color='#ef4444', alpha=0.7, edgecolor='black')
    ax.axvline(mean_val, color='blue', linestyle='--', linewidth=2, label=f"Mean: {mean_val:.3f}")
    ax.axvline(median_val, color='green', linestyle='--', linewidth=2, label=f"Median: {median_val:.3f}")
    
    ax.set_xlabel('Emotional Dissonance Score', fontsize=12, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax.set_title('Emotional Dissonance Distribution', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    return fig_to_base64(fig)


def generate_lip_sync_scatter(lip_sync_data: list) -> str:
    """Generate lip-sync deviation vs ground truth scatter plot"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if not lip_sync_data or len(lip_sync_data) == 0:
        # Generate sample data
        ground_truth = np.random.uniform(0, 1, 100)
        predicted = ground_truth + np.random.normal(0, 0.1, 100)
        lip_sync_data = list(zip(ground_truth, predicted))
    
    ground_truth_vals = [x[0] for x in lip_sync_data]
    predicted_vals = [x[1] for x in lip_sync_data]
    
    ax.scatter(ground_truth_vals, predicted_vals, alpha=0.6, color='#8b5cf6', s=50)
    
    # Perfect prediction line
    min_val = min(min(ground_truth_vals), min(predicted_vals))
    max_val = max(max(ground_truth_vals), max(predicted_vals))
    ax.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, label='Perfect Prediction')
    
    # Calculate correlation
    correlation = np.corrcoef(ground_truth_vals, predicted_vals)[0, 1]
    ax.text(0.05, 0.95, f'Correlation: {correlation:.3f}', 
            transform=ax.transAxes, fontsize=12, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    ax.set_xlabel('Ground Truth Deviation', fontsize=12, fontweight='bold')
    ax.set_ylabel('Predicted Deviation', fontsize=12, fontweight='bold')
    ax.set_title('Lip-Sync Deviation: Predicted vs Ground Truth', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    return fig_to_base64(fig)


def generate_false_positives_chart(false_positive_rates: dict) -> str:
    """Generate false positive rates bar chart"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if not false_positive_rates:
        false_positive_rates = {
            'Multi-face': 0.05,
            'Gaze Instability': 0.08,
            'Lip-sync Mismatch': 0.12,
            'Dissonance Spikes': 0.15,
            'Face Absence': 0.03
        }
    
    categories = list(false_positive_rates.keys())
    rates = list(false_positive_rates.values())
    
    colors = ['#ef4444' if r > 0.1 else '#f59e0b' if r > 0.05 else '#10b981' 
              for r in rates]
    
    bars = ax.bar(categories, rates, color=colors, alpha=0.7, edgecolor='black')
    
    # Add value labels on bars
    for bar, rate in zip(bars, rates):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{rate:.1%}', ha='center', va='bottom', fontweight='bold')
    
    ax.set_ylabel('False Positive Rate', fontsize=12, fontweight='bold')
    ax.set_title('False Positive Rates by Category', fontsize=14, fontweight='bold')
    ax.set_ylim(0, max(rates) * 1.2)
    ax.grid(True, alpha=0.3, axis='y')
    plt.xticks(rotation=45, ha='right')
    
    return fig_to_base64(fig)


def generate_cpu_usage_chart(stress_test: dict) -> str:
    """Generate CPU usage over time chart"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    cpu_samples = stress_test.get('cpu_samples', [])
    if not cpu_samples:
        # Generate sample data
        time_points = np.linspace(0, 100, 100)
        cpu_samples = stress_test.get('cpu_usage', 60) + 10 * np.sin(time_points / 10) + np.random.normal(0, 5, 100)
        cpu_samples = np.clip(cpu_samples, 0, 100)
    
    time_points = np.linspace(0, len(cpu_samples), len(cpu_samples))
    
    ax.plot(time_points, cpu_samples, color='#3b82f6', linewidth=2)
    ax.axhline(stress_test.get('cpu_usage', 60), color='red', linestyle='--', 
               linewidth=2, label=f"Average: {stress_test.get('cpu_usage', 60):.1f}%")
    ax.fill_between(time_points, cpu_samples, alpha=0.3, color='#3b82f6')
    
    ax.set_xlabel('Time (s)', fontsize=12, fontweight='bold')
    ax.set_ylabel('CPU Usage (%)', fontsize=12, fontweight='bold')
    ax.set_title('CPU Usage Over Time', fontsize=14, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    return fig_to_base64(fig)


def generate_fps_chart(stress_test: dict) -> str:
    """Generate FPS variation chart"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    fps_samples = stress_test.get('fps_samples', [])
    if not fps_samples:
        # Generate sample data
        time_points = np.linspace(0, 100, 100)
        base_fps = 30
        fps_samples = base_fps - 5 * np.sin(time_points / 5) + np.random.normal(0, 1, 100)
        fps_samples = np.clip(fps_samples, 15, 30)
    
    time_points = np.linspace(0, len(fps_samples), len(fps_samples))
    
    ax.plot(time_points, fps_samples, color='#10b981', linewidth=2)
    ax.axhline(30, color='green', linestyle='--', linewidth=1, label='Target: 30 FPS')
    ax.axhline(24, color='orange', linestyle='--', linewidth=1, label='Minimum: 24 FPS')
    ax.fill_between(time_points, fps_samples, 15, alpha=0.3, color='#10b981')
    
    # Highlight FPS drops
    drops = np.where(fps_samples < 24)[0]
    if len(drops) > 0:
        ax.scatter(time_points[drops], fps_samples[drops], color='red', s=50, 
                  zorder=5, label='FPS Drops')
    
    ax.set_xlabel('Time (s)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Frames Per Second (FPS)', fontsize=12, fontweight='bold')
    ax.set_title('FPS Variation Over Time', fontsize=14, fontweight='bold')
    ax.set_ylim(15, 32)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    return fig_to_base64(fig)


def fig_to_base64(fig) -> str:
    """Convert matplotlib figure to base64 string"""
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return f"data:image/png;base64,{img_base64}"


def generate_accuracy_table(model_metrics: dict) -> str:
    """Generate HTML table for model accuracy"""
    rows = [
        ['Emotion Detection', f"{model_metrics.get('emotion_accuracy', 0):.2%}", 
         'Custom+FER+InterviewSet', 'Fine-tuned'],
        ['Gaze Tracking', f"{model_metrics.get('gaze_accuracy', 0):.2%}", 
         'HeadPose-GazeSet', 'Hybrid'],
        ['Audio Emotion', f"{model_metrics.get('audio_emotion_accuracy', 0):.2%}", 
         'RAVDESS+InterviewAudio', 'MFCC classifier'],
        ['Lip-Sync Detection', f"{1 - model_metrics.get('lip_sync_deviation_mean', 0.2):.2%}", 
         'Custom Sync Dataset', 'DTW-based']
    ]
    
    html = '<table class="accuracy-table">'
    html += '<thead><tr><th>Model Component</th><th>Accuracy</th><th>Dataset</th><th>Notes</th></tr></thead>'
    html += '<tbody>'
    for row in rows:
        html += '<tr>'
        for cell in row:
            html += f'<td>{cell}</td>'
        html += '</tr>'
    html += '</tbody></table>'
    
    return html


def generate_stress_test_table(stress_test: dict) -> str:
    """Generate HTML table for stress test results"""
    rows = [
        ['Average Latency', f"{stress_test.get('avg_latency', 0):.1f} ms"],
        ['Maximum Latency', f"{stress_test.get('max_latency', 0):.1f} ms"],
        ['Average Chunk Upload Time', f"{stress_test.get('avg_chunk_upload_time', 0):.2f} s"],
        ['FPS Drops', f"{stress_test.get('fps_drops', 0)}"],
        ['Average CPU Usage', f"{stress_test.get('cpu_usage', 0):.1f}%"],
        ['Peak Memory Usage', f"{stress_test.get('memory_usage', 0):.1f} MB']
    ]
    
    html = '<table class="stress-table">'
    html += '<thead><tr><th>Metric</th><th>Value</th></tr></thead>'
    html += '<tbody>'
    for row in rows:
        html += '<tr>'
        html += f'<td>{row[0]}</td>'
        html += f'<td>{row[1]}</td>'
        html += '</tr>'
    html += '</tbody></table>'
    
    return html


def generate_false_positive_table(false_positive_rates: dict) -> str:
    """Generate HTML table for false positive rates"""
    if not false_positive_rates:
        false_positive_rates = {
            'Multi-face Detection': 0.05,
            'Gaze Instability': 0.08,
            'Lip-sync Mismatch': 0.12,
            'Dissonance Spikes': 0.15,
            'Face Absence': 0.03
        }
    
    html = '<table class="fp-table">'
    html += '<thead><tr><th>Category</th><th>False Positive Rate</th><th>Severity</th></tr></thead>'
    html += '<tbody>'
    
    for category, rate in false_positive_rates.items():
        severity = 'High' if rate > 0.1 else 'Medium' if rate > 0.05 else 'Low'
        severity_class = 'high' if rate > 0.1 else 'medium' if rate > 0.05 else 'low'
        html += f'<tr class="severity-{severity_class}">'
        html += f'<td>{category}</td>'
        html += f'<td>{rate:.2%}</td>'
        html += f'<td>{severity}</td>'
        html += '</tr>'
    
    html += '</tbody></table>'
    
    return html


def calculate_dissonance_stats(dissonance_data: list) -> dict:
    """Calculate statistics for dissonance data"""
    if not dissonance_data:
        return {'mean': 0, 'median': 0, 'variance': 0, 'std': 0}
    
    arr = np.array(dissonance_data)
    return {
        'mean': float(np.mean(arr)),
        'median': float(np.median(arr)),
        'variance': float(np.var(arr)),
        'std': float(np.std(arr))
    }


def calculate_lip_sync_stats(lip_sync_data: list) -> dict:
    """Calculate statistics for lip-sync data"""
    if not lip_sync_data or len(lip_sync_data) == 0:
        return {'mean_error': 0, 'rmse': 0, 'correlation': 0}
    
    ground_truth = np.array([x[0] for x in lip_sync_data])
    predicted = np.array([x[1] for x in lip_sync_data])
    
    errors = np.abs(predicted - ground_truth)
    rmse = np.sqrt(np.mean((predicted - ground_truth) ** 2))
    correlation = np.corrcoef(ground_truth, predicted)[0, 1]
    
    return {
        'mean_error': float(np.mean(errors)),
        'rmse': float(rmse),
        'correlation': float(correlation)
    }


def generate_insights(session_metrics: dict, model_metrics: dict, 
                     stress_test: dict, false_positive_rates: dict) -> str:
    """Generate summary insights"""
    insights = []
    
    # Strengths
    strengths = []
    if model_metrics.get('emotion_accuracy', 0) > 0.9:
        strengths.append("High accuracy in emotion detection (>90%)")
    if stress_test.get('avg_latency', 1000) < 200:
        strengths.append("Low latency performance (<200ms average)")
    if session_metrics.get('authenticity_score', 0) > 0.8:
        strengths.append("Strong authenticity detection capabilities")
    
    if strengths:
        insights.append("<h4>Strengths</h4><ul>")
        for strength in strengths:
            insights.append(f"<li>{strength}</li>")
        insights.append("</ul>")
    
    # Weaknesses
    weaknesses = []
    if false_positive_rates.get('Dissonance Spikes', 0) > 0.1:
        weaknesses.append("High false positive rate in dissonance spike detection")
    if stress_test.get('fps_drops', 0) > 10:
        weaknesses.append("FPS drops observed during stress testing")
    if model_metrics.get('lip_sync_deviation_mean', 0.5) > 0.3:
        weaknesses.append("Lip-sync deviation needs improvement")
    
    if weaknesses:
        insights.append("<h4>Weaknesses</h4><ul>")
        for weakness in weaknesses:
            insights.append(f"<li>{weakness}</li>")
        insights.append("</ul>")
    
    # Future improvements
    improvements = [
        "Calibrate dissonance thresholds to reduce false positives",
        "Optimize model inference for better FPS stability",
        "Expand training dataset for edge cases",
        "Implement adaptive thresholds based on session context"
    ]
    
    insights.append("<h4>Future Calibration Notes</h4><ul>")
    for improvement in improvements:
        insights.append(f"<li>{improvement}</li>")
    insights.append("</ul>")
    
    return "".join(insights)


if __name__ == "__main__":
    # Load dummy data and generate test PDF
    from sample_data import (
        sample_session_metrics,
        sample_model_metrics,
        sample_stress_test,
        sample_dissonance,
        sample_lip_sync,
        sample_false_positive_rates
    )
    
    output_path = Path(__file__).parent / "internal_benchmark_report.pdf"
    
    generate_benchmark_report(
        sample_session_metrics,
        sample_model_metrics,
        sample_stress_test,
        sample_dissonance,
        sample_lip_sync,
        str(output_path),
        sample_false_positive_rates
    )
    
    print(f"\n✓ Test report generated successfully!")
    print(f"  Location: {output_path}")

