/**
 * Lip-Sync Deviation Chart
 * Shows DTW deviation and playback/deepfake probability
 */

let lipSyncChartInstance = null;

function initLipSyncChart() {
    const ctx = document.getElementById('lipSyncChart');
    if (!ctx) return;

    lipSyncChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Sync Deviation (DTW)',
                    data: [],
                    borderColor: 'rgb(239, 68, 68)',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.4,
                    fill: true,
                    yAxisID: 'y'
                },
                {
                    label: 'Playback/Deepfake Probability',
                    data: [],
                    borderColor: 'rgb(251, 191, 36)',
                    backgroundColor: 'rgba(251, 191, 36, 0.1)',
                    tension: 0.4,
                    fill: true,
                    yAxisID: 'y1'
                },
                {
                    label: 'Authenticity Score',
                    data: [],
                    borderColor: 'rgb(34, 197, 94)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    tension: 0.4,
                    fill: false,
                    yAxisID: 'y'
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
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Deviation / Authenticity',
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
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Probability',
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    min: 0,
                    max: 1,
                    ticks: {
                        color: window.matchMedia('(prefers-color-scheme: dark)').matches ? '#fff' : '#000'
                    },
                    grid: {
                        drawOnChartArea: false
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

function updateLipSyncChart(summaryData, timelineData) {
    if (!lipSyncChartInstance) {
        initLipSyncChart();
    }

    // Get lip-sync data from summary or timeline
    const lipSyncData = summaryData.timeline?.lip_sync_deviation || [];
    
    if (lipSyncData.length > 0) {
        const labels = lipSyncData.map(d => d.time || 0);
        const deviations = lipSyncData.map(d => d.value || 0);
        const probabilities = lipSyncData.map(d => {
            // Estimate playback probability from deviation
            return Math.min(1.0, d.value * 2.0);
        });
        const authenticity = lipSyncData.map(d => Math.max(0.0, 1.0 - d.value));

        lipSyncChartInstance.data.labels = labels;
        lipSyncChartInstance.data.datasets[0].data = deviations;
        lipSyncChartInstance.data.datasets[1].data = probabilities;
        lipSyncChartInstance.data.datasets[2].data = authenticity;
    } else {
        // Fallback: use single value from summary
        const syncDeviation = summaryData.summary?.authenticity_score ? 
            (1.0 - summaryData.summary.authenticity_score) : 0.5;
        const playbackProb = summaryData.summary?.cheating_suspicion_score || 0.5;
        const authenticity = summaryData.summary?.authenticity_score || 0.5;

        lipSyncChartInstance.data.labels = [0];
        lipSyncChartInstance.data.datasets[0].data = [syncDeviation];
        lipSyncChartInstance.data.datasets[1].data = [playbackProb];
        lipSyncChartInstance.data.datasets[2].data = [authenticity];
    }

    lipSyncChartInstance.update('none');
}

function destroyLipSyncChart() {
    if (lipSyncChartInstance) {
        lipSyncChartInstance.destroy();
        lipSyncChartInstance = null;
    }
}


