/**
 * Emotional Dissonance Timeline Chart
 * Displays the gap between visual and audio emotions over time
 */

let dissonanceChartInstance = null;

function initDissonanceChart() {
    const ctx = document.getElementById('dissonanceChart');
    if (!ctx) return;

    dissonanceChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Emotional Dissonance',
                data: [],
                borderColor: 'rgb(239, 68, 68)',
                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                tension: 0.4,
                fill: true
            }, {
                label: 'High Risk Threshold',
                data: [],
                borderColor: 'rgb(220, 38, 38)',
                borderDash: [5, 5],
                borderWidth: 2,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    }
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time (seconds)',
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    ticks: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    grid: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)'
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Dissonance Score',
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    min: 0,
                    max: 1,
                    ticks: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    grid: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)'
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

function updateDissonanceChart(timelineData) {
    if (!dissonanceChartInstance) {
        initDissonanceChart();
    }

    const fusionResults = timelineData.fusion_results || [];
    const labels = fusionResults.map(r => r.timestamp || 0);
    const dissonanceValues = fusionResults.map(r => r.emotional_dissonance || 0);
    
    // High risk threshold (0.7)
    const thresholdData = new Array(labels.length).fill(0.7);

    dissonanceChartInstance.data.labels = labels;
    dissonanceChartInstance.data.datasets[0].data = dissonanceValues;
    dissonanceChartInstance.data.datasets[1].data = thresholdData;

    // Highlight high-risk segments
    const highRiskIndices = dissonanceValues.map((val, idx) => val > 0.7 ? idx : -1).filter(idx => idx !== -1);
    if (highRiskIndices.length > 0) {
        // Add annotation or change color for high-risk points
        dissonanceChartInstance.data.datasets[0].pointBackgroundColor = dissonanceValues.map(val => 
            val > 0.7 ? 'rgb(220, 38, 38)' : 'rgb(239, 68, 68)'
        );
    }

    dissonanceChartInstance.update('none');
}

function destroyDissonanceChart() {
    if (dissonanceChartInstance) {
        dissonanceChartInstance.destroy();
        dissonanceChartInstance = null;
    }
}


