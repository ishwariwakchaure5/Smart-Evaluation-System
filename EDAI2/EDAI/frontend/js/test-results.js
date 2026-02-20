/**
 * Test Results Display and Analysis
 */

let results = null;

document.addEventListener('DOMContentLoaded', () => {
    // Load results from sessionStorage
    const resultsData = sessionStorage.getItem('testResults');
    
    if (!resultsData) {
        alert('No test results found');
        window.location.href = 'topic-selection.html';
        return;
    }
    
    results = JSON.parse(resultsData);
    
    // Display results
    displayResults();
    
    // Create charts
    createDifficultyChart();
    createAnswerChart();
    
    // Display question analysis
    displayQuestionAnalysis();
});

function displayResults() {
    // Session ID
    document.getElementById('sessionId').textContent = results.sessionId;
    
    // Score
    const scorePercent = Math.round(results.score);
    document.getElementById('scorePercent').textContent = scorePercent + '%';
    
    // Score label
    let label = '';
    let color = '';
    if (scorePercent >= 90) {
        label = 'Excellent!';
        color = 'linear-gradient(135deg, #10b981 0%, #059669 100%)';
    } else if (scorePercent >= 75) {
        label = 'Very Good!';
        color = 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)';
    } else if (scorePercent >= 60) {
        label = 'Good';
        color = 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)';
    } else if (scorePercent >= 40) {
        label = 'Fair';
        color = 'linear-gradient(135deg, #f97316 0%, #ea580c 100%)';
    } else {
        label = 'Needs Improvement';
        color = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)';
    }
    
    document.getElementById('scoreLabel').textContent = label;
    document.getElementById('scoreCircle').style.background = color;
    
    // Stats
    document.getElementById('correctCount').textContent = results.correct;
    document.getElementById('incorrectCount').textContent = results.total - results.correct;
    
    // Time
    const minutes = Math.floor(results.timeTaken / 60);
    const seconds = results.timeTaken % 60;
    document.getElementById('timeTaken').textContent = 
        `${minutes}:${seconds.toString().padStart(2, '0')}`;
    
    // Topic
    document.getElementById('topicName').textContent = formatTopicName(results.topic);
}

function formatTopicName(topic) {
    return topic.split('-').map(word => 
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

function createDifficultyChart() {
    // Analyze performance by difficulty
    const analysis = {
        easy: { correct: 0, total: 0 },
        medium: { correct: 0, total: 0 },
        hard: { correct: 0, total: 0 }
    };
    
    results.questions.forEach((q, index) => {
        const difficulty = q.difficulty;
        analysis[difficulty].total++;
        if (results.userAnswers[index] === q.correct) {
            analysis[difficulty].correct++;
        }
    });
    
    const ctx = document.getElementById('difficultyChart');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Easy', 'Medium', 'Hard'],
            datasets: [{
                label: 'Correct',
                data: [
                    analysis.easy.correct,
                    analysis.medium.correct,
                    analysis.hard.correct
                ],
                backgroundColor: '#10b981'
            }, {
                label: 'Incorrect',
                data: [
                    analysis.easy.total - analysis.easy.correct,
                    analysis.medium.total - analysis.medium.correct,
                    analysis.hard.total - analysis.hard.correct
                ],
                backgroundColor: '#ef4444'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                x: { stacked: true },
                y: { stacked: true, beginAtZero: true }
            },
            plugins: {
                legend: { position: 'top' }
            }
        }
    });
}

function createAnswerChart() {
    const ctx = document.getElementById('answerChart');
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Correct', 'Incorrect', 'Unanswered'],
            datasets: [{
                data: [
                    results.correct,
                    results.total - results.correct - (results.total - Object.keys(results.userAnswers).length),
                    results.total - Object.keys(results.userAnswers).length
                ],
                backgroundColor: ['#10b981', '#ef4444', '#6b7280']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}

function displayQuestionAnalysis() {
    const tbody = document.getElementById('questionsTable');
    tbody.innerHTML = '';
    
    results.questions.forEach((q, index) => {
        const userAnswer = results.userAnswers[index];
        const isCorrect = userAnswer === q.correct;
        const answered = userAnswer !== undefined;
        
        const row = document.createElement('tr');
        row.className = 'border-b hover:bg-gray-50';
        row.innerHTML = `
            <td class="px-4 py-3 font-semibold">${index + 1}</td>
            <td class="px-4 py-3">
                <span class="px-2 py-1 rounded text-xs font-semibold ${
                    q.difficulty === 'easy' ? 'bg-green-100 text-green-800' :
                    q.difficulty === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-red-100 text-red-800'
                }">
                    ${q.difficulty.toUpperCase()}
                </span>
            </td>
            <td class="px-4 py-3 text-sm">${q.question.substring(0, 60)}...</td>
            <td class="px-4 py-3 text-sm">
                ${answered ? 
                    `<span class="${isCorrect ? 'text-green-600' : 'text-red-600'} font-semibold">
                        ${String.fromCharCode(65 + userAnswer)}. ${q.options[userAnswer].substring(0, 20)}...
                    </span>` : 
                    '<span class="text-gray-400">Not answered</span>'
                }
            </td>
            <td class="px-4 py-3 text-sm text-green-600 font-semibold">
                ${String.fromCharCode(65 + q.correct)}. ${q.options[q.correct].substring(0, 20)}...
            </td>
            <td class="px-4 py-3 text-center">
                ${isCorrect ? 
                    '<span class="text-green-600 text-2xl">✓</span>' : 
                    '<span class="text-red-600 text-2xl">✗</span>'
                }
            </td>
        `;
        tbody.appendChild(row);
    });
}
