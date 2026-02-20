/**
 * Audio/Prosody Analysis Chart
 * Displays audio features timeline including pitch, energy, and speaking rate
 */

function createAudioProsodyChart(data) {
    const ctx = document.getElementById('audioProsodyChart');
    if (!ctx) return;

    // Destroy existing chart if it exists
    if (window.audioProsodyChartInstance) {
        window.audioProsodyChartInstance.destroy();
    }

    // Extract audio data
    const audioData = data.audio_windows || [];
    
    if (audioData.length === 0) {
        // Show "No data available" message
        ctx.parentElement.innerHTML = `
            <div class="text-center py-12 text-gray-500 dark:text-gray-400">
                <svg class="w-16 h-16 mx-auto mb-4 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"></path>
                </svg>
                <p class="text-lg font-medium">No Audio Data Available</p>
                <p class="text-sm mt-2">Audio analysis data will appear here once processing is complete.</p>
            </div>
        `;
        return;
    }

    // Prepare data
    const timestamps = audioData.map(d => d.timestamp || 0);
    const pitch = audioData.map(d => d.pitch_mean || 0);
    const energy = audioData.map(d => d.energy_mean || 0);
    const speakingRate = audioData.map(d => d.speaking_rate || 0);

    // Normalize data for better visualization
    const normalizeArray = (arr) => {
        const max = Math.max(...arr);
        const min = Math.min(...arr);
        const range = max - min || 1;
        return arr.map(val => ((val - min) / range) * 100);
    };

    const normalizedPitch = normalizeArray(pitch);
    const normalizedEnergy = normalizeArray(energy);
    const normalizedRate = normalizeArray(speakingRate);

    // Create chart
    window.audioProsodyChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: timestamps.map(t => `${Math.floor(t)}s`),
            datasets: [
                {
                    label: 'Pitch',
                    data: normalizedPitch,
                    borderColor: 'rgb(59, 130, 246)',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Energy',
                    data: normalizedEnergy,
                    borderColor: 'rgb(16, 185, 129)',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Speaking Rate',
                    data: normalizedRate,
                    borderColor: 'rgb(245, 158, 11)',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            aspectRatio: 2.5,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        color: document.documentElement.classList.contains('dark') ? '#fff' : '#000',
                        usePointStyle: true,
                        padding: 15
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return `${context.dataset.label}: ${context.parsed.y.toFixed(1)}%`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time',
                        color: document.documentElement.classList.contains('dark') ? '#9ca3af' : '#4b5563'
                    },
                    grid: {
                        color: document.documentElement.classList.contains('dark') ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)'
                    },
                    ticks: {
                        color: document.documentElement.classList.contains('dark') ? '#9ca3af' : '#4b5563',
                        maxRotation: 45,
                        minRotation: 0
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Normalized Value (%)',
                        color: document.documentElement.classList.contains('dark') ? '#9ca3af' : '#4b5563'
                    },
                    grid: {
                        color: document.documentElement.classList.contains('dark') ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)'
                    },
                    ticks: {
                        color: document.documentElement.classList.contains('dark') ? '#9ca3af' : '#4b5563'
                    },
                    min: 0,
                    max: 100
                }
            }
        }
    });
}
