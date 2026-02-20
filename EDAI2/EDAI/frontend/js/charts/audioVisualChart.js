/**
 * Audio-Visual Emotion Comparison Chart
 * Dual-line graph comparing visual and audio emotions
 */

let audioVisualChartInstance = null;

function initAudioVisualChart() {
    const ctx = document.getElementById('audioVisualChart');
    if (!ctx) return;

    audioVisualChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Visual Emotion Score',
                    data: [],
                    borderColor: 'rgb(59, 130, 246)',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Audio Emotion Score',
                    data: [],
                    borderColor: 'rgb(236, 72, 153)',
                    backgroundColor: 'rgba(236, 72, 153, 0.1)',
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Dissonance Gap',
                    data: [],
                    borderColor: 'rgb(239, 68, 68)',
                    backgroundColor: 'rgba(239, 68, 68, 0.2)',
                    tension: 0.4,
                    fill: true,
                    borderDash: [5, 5]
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
                        text: 'Emotion Score',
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

function updateAudioVisualChart(timelineData) {
    if (!audioVisualChartInstance) {
        initAudioVisualChart();
    }

    const fusionResults = timelineData.fusion_results || [];
    const labels = fusionResults.map(r => r.timestamp || 0);

    // Compute overall emotion scores
    const visualScores = fusionResults.map(r => {
        const emotions = r.face_emotion || {};
        // Weighted positive emotion score
        return (emotions.happy || 0) * 0.5 + (emotions.neutral || 0) * 0.3 - 
               ((emotions.angry || 0) + (emotions.fear || 0) + (emotions.sad || 0)) * 0.2;
    });

    const audioScores = fusionResults.map(r => {
        const emotions = r.audio_emotion || {};
        return (emotions.happy || 0) * 0.5 + (emotions.neutral || 0) * 0.3 - 
               ((emotions.angry || 0) + (emotions.fear || 0) + (emotions.sad || 0)) * 0.2;
    });

    const dissonanceGaps = fusionResults.map(r => r.emotional_dissonance || 0);

    audioVisualChartInstance.data.labels = labels;
    audioVisualChartInstance.data.datasets[0].data = visualScores;
    audioVisualChartInstance.data.datasets[1].data = audioScores;
    audioVisualChartInstance.data.datasets[2].data = dissonanceGaps;

    audioVisualChartInstance.update('none');
}

function destroyAudioVisualChart() {
    if (audioVisualChartInstance) {
        audioVisualChartInstance.destroy();
        audioVisualChartInstance = null;
    }
}


