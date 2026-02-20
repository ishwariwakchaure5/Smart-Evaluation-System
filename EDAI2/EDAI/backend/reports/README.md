# NeuroEval Benchmark Report Generator

## Overview

The Benchmark Report Generator produces professionally formatted PDF reports containing comprehensive analytics for NeuroEval system performance, model accuracy, and behavioral analysis.

## Features

- **Accuracy Tables**: Model performance metrics for emotion detection, gaze tracking, audio emotion, and lip-sync
- **Stress Testing Results**: Latency, FPS, CPU/memory usage, chunk upload timing
- **False-Positive Analysis**: Rates by category with visualizations
- **Emotional Dissonance Distribution**: Statistical analysis and histograms
- **Lip-Sync Deviation Analysis**: Predicted vs ground truth comparisons
- **Session & Model Metrics**: Comprehensive summary tables

## Usage

### Generate Report Programmatically

```python
from reports.benchmark_report import generate_benchmark_report
from reports.sample_data import (
    sample_session_metrics,
    sample_model_metrics,
    sample_stress_test,
    sample_dissonance,
    sample_lip_sync,
    sample_false_positive_rates
)

generate_benchmark_report(
    session_metrics=sample_session_metrics(),
    model_metrics=sample_model_metrics(),
    stress_test=sample_stress_test(),
    dissonance_data=sample_dissonance(),
    lip_sync_data=sample_lip_sync(),
    output_path="benchmark_report.pdf",
    false_positive_rates=sample_false_positive_rates()
)
```

### Generate via API

```bash
# POST request to generate report
curl -X POST http://localhost:5000/api/generate_benchmark_report/<session_id>

# Download generated report
curl http://localhost:5000/api/download_report/<filename> --output report.pdf
```

### Test Report Generation

```bash
cd backend/reports
python benchmark_report.py
```

This will generate `internal_benchmark_report.pdf` using sample data.

## Report Structure

1. **Cover Page**: Title, date, version
2. **Executive Summary**: Key metrics at a glance
3. **Model Accuracy Tables**: Component-wise accuracy metrics
4. **Stress-Testing Results**: Performance under load
5. **False-Positive Rates**: Analysis by category
6. **Emotional Dissonance Distribution**: Statistical analysis
7. **Lip-Sync Deviation Analysis**: Predicted vs ground truth
8. **Final Summary & Insights**: Strengths, weaknesses, recommendations

## Data Format

### Session Metrics
```python
{
    'avg_dissonance': float,      # 0-1
    'max_dissonance': float,      # 0-1
    'gaze_stability_index': float, # 0-1
    'lip_sync_integrity': float,  # 0-1
    'authenticity_score': float,   # 0-1
    'cheating_risk_score': float   # 0-1
}
```

### Model Metrics
```python
{
    'emotion_accuracy': float,           # 0-1
    'gaze_accuracy': float,             # 0-1
    'audio_emotion_accuracy': float,     # 0-1
    'lip_sync_deviation_mean': float,    # 0-1
    'lip_sync_deviation_std': float      # 0-1
}
```

### Stress Test
```python
{
    'avg_latency': float,              # ms
    'max_latency': float,              # ms
    'avg_chunk_upload_time': float,    # seconds
    'fps_drops': int,
    'cpu_usage': float,                # percentage
    'memory_usage': float,             # MB
    'latency_samples': [float, ...],  # optional
    'cpu_samples': [float, ...],      # optional
    'fps_samples': [float, ...]        # optional
}
```

### Dissonance Data
```python
[float, float, ...]  # List of dissonance values (0-1)
```

### Lip-Sync Data
```python
[(ground_truth, predicted), ...]  # List of tuples
```

### False Positive Rates
```python
{
    'Category Name': float,  # Rate as decimal (0-1)
    ...
}
```

## Charts Generated

1. **Latency Distribution**: Histogram with mean/max markers
2. **Dissonance Histogram**: Distribution with statistics
3. **Lip-Sync Scatter Plot**: Predicted vs ground truth with correlation
4. **False Positives Bar Chart**: Rates by category
5. **CPU Usage Timeline**: Usage over time
6. **FPS Variation**: FPS over time with drop markers

## Customization

### Modify Template

Edit `report_templates/template.html` to change layout and content structure.

### Modify Styling

Edit `report_templates/styles.css` to customize colors, fonts, and layout.

### Add New Charts

1. Create chart generation function in `benchmark_report.py`
2. Call it in `generate_benchmark_report()`
3. Add placeholder in `template.html`: `{{CHART_YOUR_CHART}}`
4. Replace placeholder in `fill_template()`

## Dependencies

- **WeasyPrint**: HTML to PDF conversion
- **matplotlib**: Chart generation
- **numpy**: Statistical calculations

## Output

PDF reports are generated in A4 format with:
- Professional styling
- Embedded charts (base64 images)
- Page numbers
- Print-optimized layout

## Notes

- Charts are embedded as base64-encoded PNG images
- All charts use 150 DPI for high quality
- Template supports dark mode (CSS media query)
- Reports are optimized for both screen and print viewing


