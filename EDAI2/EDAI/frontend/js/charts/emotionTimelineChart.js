/**
 * Emotion Timeline Chart
 * Shows visual and audio emotion curves over time
 */

let emotionTimelineChartInstance = null;

function initEmotionTimelineChart() {
    const ctx = document.getElementById('emotionTimelineChart');
    if (!ctx) return;

    emotionTimelineChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Visual Emotion (Happy)',
                    data: [],
                    borderColor: 'rgb(34, 197, 94)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    tension: 0.4,
                    fill: false
                },
                {
                    label: 'Visual Emotion (Neutral)',
                    data: [],
                    borderColor: 'rgb(156, 163, 175)',
                    backgroundColor: 'rgba(156, 163, 175, 0.1)',
                    tension: 0.4,
                    fill: false
                },
                {
                    label: 'Visual Emotion (Stress)',
                    data: [],
                    borderColor: 'rgb(239, 68, 68)',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.4,
                    fill: false
                },
                {
                    label: 'Audio Emotion (Happy)',
                    data: [],
                    borderColor: 'rgb(34, 197, 94)',
                    borderDash: [5, 5],
                    backgroundColor: 'rgba(34, 197, 94, 0.05)',
                    tension: 0.4,
                    fill: false
                },
                {
                    label: 'Audio Emotion (Neutral)',
                    data: [],
                    borderColor: 'rgb(156, 163, 175)',
                    borderDash: [5, 5],
                    backgroundColor: 'rgba(156, 163, 175, 0.05)',
                    tension: 0.4,
                    fill: false
                },
                {
                    label: 'Audio Emotion (Stress)',
                    data: [],
                    borderColor: 'rgb(239, 68, 68)',
                    borderDash: [5, 5],
                    backgroundColor: 'rgba(239, 68, 68, 0.05)',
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
                        text: 'Emotion Intensity',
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

function updateEmotionTimelineChart(timelineData) {
    if (!emotionTimelineChartInstance) {
        initEmotionTimelineChart();
    }

    const fusionResults = timelineData.fusion_results || [];
    const labels = fusionResults.map(r => r.timestamp || 0);

    // Extract emotion values
    const visualHappy = fusionResults.map(r => {
        const emotions = r.face_emotion || {};
        return emotions.happy || 0;
    });
    const visualNeutral = fusionResults.map(r => {
        const emotions = r.face_emotion || {};
        return emotions.neutral || 0;
    });
    const visualStress = fusionResults.map(r => {
        const emotions = r.face_emotion || {};
        return (emotions.angry || 0) + (emotions.fear || 0) + (emotions.sad || 0);
    });

    const audioHappy = fusionResults.map(r => {
        const emotions = r.audio_emotion || {};
        return emotions.happy || 0;
    });
    const audioNeutral = fusionResults.map(r => {
        const emotions = r.audio_emotion || {};
        return emotions.neutral || 0;
    });
    const audioStress = fusionResults.map(r => {
        const emotions = r.audio_emotion || {};
        return (emotions.angry || 0) + (emotions.fear || 0) + (emotions.sad || 0);
    });

    emotionTimelineChartInstance.data.labels = labels;
    emotionTimelineChartInstance.data.datasets[0].data = visualHappy;
    emotionTimelineChartInstance.data.datasets[1].data = visualNeutral;
    emotionTimelineChartInstance.data.datasets[2].data = visualStress;
    emotionTimelineChartInstance.data.datasets[3].data = audioHappy;
    emotionTimelineChartInstance.data.datasets[4].data = audioNeutral;
    emotionTimelineChartInstance.data.datasets[5].data = audioStress;

    emotionTimelineChartInstance.update('none');
}

function destroyEmotionTimelineChart() {
    if (emotionTimelineChartInstance) {
        emotionTimelineChartInstance.destroy();
        emotionTimelineChartInstance = null;
    }
}


