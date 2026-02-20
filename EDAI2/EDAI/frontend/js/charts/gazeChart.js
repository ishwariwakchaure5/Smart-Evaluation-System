/**
 * Gaze Stability and Direction Chart
 * Displays gaze patterns over time
 */

let gazeChartInstance = null;
let gazeHeatmapInstance = null;

function initGazeChart() {
    const ctx = document.getElementById('gazeChart');
    if (!ctx) return;

    gazeChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Gaze Stability',
                data: [],
                borderColor: 'rgb(59, 130, 246)',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                tension: 0.4,
                fill: true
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
                        text: 'Stability Score',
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
            }
        }
    });
}

function initGazeHeatmap() {
    const ctx = document.getElementById('gazeHeatmapChart');
    if (!ctx) return;

    gazeHeatmapInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Center', 'Left', 'Right', 'Up', 'Down', 'Offscreen'],
            datasets: [{
                label: 'Gaze Pattern Distribution',
                data: [0, 0, 0, 0, 0, 0],
                backgroundColor: [
                    'rgba(34, 197, 94, 0.8)',
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(251, 191, 36, 0.8)',
                    'rgba(251, 191, 36, 0.8)',
                    'rgba(239, 68, 68, 0.8)'
                ],
                borderColor: [
                    'rgb(34, 197, 94)',
                    'rgb(59, 130, 246)',
                    'rgb(59, 130, 246)',
                    'rgb(251, 191, 36)',
                    'rgb(251, 191, 36)',
                    'rgb(239, 68, 68)'
                ],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    grid: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)'
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    grid: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)'
                    }
                }
            }
        }
    });
}

function updateGazeChart(timelineData) {
    if (!gazeChartInstance) {
        initGazeChart();
    }
    if (!gazeHeatmapInstance) {
        initGazeHeatmap();
    }

    const fusionResults = timelineData.fusion_results || [];
    const labels = fusionResults.map(r => r.timestamp || 0);
    const stabilityValues = fusionResults.map(r => r.gaze_stability || 0);

    gazeChartInstance.data.labels = labels;
    gazeChartInstance.data.datasets[0].data = stabilityValues;
    gazeChartInstance.update('none');

    // Update heatmap
    const gazePatterns = {
        center: 0,
        left: 0,
        right: 0,
        up: 0,
        down: 0,
        offscreen: 0
    };

    fusionResults.forEach(result => {
        const pattern = result.gaze_pattern || 'center';
        if (gazePatterns.hasOwnProperty(pattern)) {
            gazePatterns[pattern]++;
        }
    });

    gazeHeatmapInstance.data.datasets[0].data = [
        gazePatterns.center,
        gazePatterns.left,
        gazePatterns.right,
        gazePatterns.up,
        gazePatterns.down,
        gazePatterns.offscreen
    ];
    gazeHeatmapInstance.update('none');
}

function destroyGazeChart() {
    if (gazeChartInstance) {
        gazeChartInstance.destroy();
        gazeChartInstance = null;
    }
    if (gazeHeatmapInstance) {
        gazeHeatmapInstance.destroy();
        gazeHeatmapInstance = null;
    }
}


