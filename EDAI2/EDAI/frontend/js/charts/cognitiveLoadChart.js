/**
 * Cognitive Load Curve Chart
 * Displays cognitive load, stress, and anxiety metrics
 */

let cognitiveLoadChartInstance = null;

function initCognitiveLoadChart() {
    const ctx = document.getElementById('cognitiveLoadChart');
    if (!ctx) return;

    cognitiveLoadChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Cognitive Load',
                    data: [],
                    borderColor: 'rgb(139, 92, 246)',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Stress Level',
                    data: [],
                    borderColor: 'rgb(239, 68, 68)',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.4,
                    fill: false
                },
                {
                    label: 'Anxiety Level',
                    data: [],
                    borderColor: 'rgb(251, 191, 36)',
                    backgroundColor: 'rgba(251, 191, 36, 0.1)',
                    tension: 0.4,
                    fill: false
                }
            ]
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
                        text: 'Load/Stress Score',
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

function updateCognitiveLoadChart(timelineData) {
    if (!cognitiveLoadChartInstance) {
        initCognitiveLoadChart();
    }

    const fusionResults = timelineData.fusion_results || [];
    const labels = fusionResults.map(r => r.timestamp || 0);
    const cognitiveLoad = fusionResults.map(r => r.cognitive_load || 0);
    const stressLevel = fusionResults.map(r => r.stress_level || 0);
    const anxietyLevel = fusionResults.map(r => r.anxiety_level || 0);

    cognitiveLoadChartInstance.data.labels = labels;
    cognitiveLoadChartInstance.data.datasets[0].data = cognitiveLoad;
    cognitiveLoadChartInstance.data.datasets[1].data = stressLevel;
    cognitiveLoadChartInstance.data.datasets[2].data = anxietyLevel;

    cognitiveLoadChartInstance.update('none');
}

function destroyCognitiveLoadChart() {
    if (cognitiveLoadChartInstance) {
        cognitiveLoadChartInstance.destroy();
        cognitiveLoadChartInstance = null;
    }
}


