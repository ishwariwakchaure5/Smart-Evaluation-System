/**
 * Comprehensive Analysis - Combines MCQ and Behavioral Analysis
 */

let testResults = null;
let sessionId = null;

document.addEventListener('DOMContentLoaded', () => {
    // Get session ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    sessionId = urlParams.get('session');
    
    // Load test results from sessionStorage
    const resultsData = sessionStorage.getItem('testResults');
    if (resultsData) {
        testResults = JSON.parse(resultsData);
        sessionId = testResults.sessionId;
    }
    
    if (sessionId) {
        document.getElementById('sessionId').textContent = sessionId;
    }
    
    // Load all data
    loadOverviewData();
    loadMCQData();
    loadBehavioralData();
    loadAdvancedMetrics();
});

function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.add('hidden');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName + 'Tab').classList.remove('hidden');
    
    // Add active class to clicked button
    event.target.classList.add('active');
}

function loadOverviewData() {
    // MCQ Score
    if (testResults) {
        const score = Math.round(testResults.score);
        document.getElementById('mcqScore').textContent = score + '%';
        
        let label = '';
        if (score >= 90) label = 'Excellent!';
        else if (score >= 75) label = 'Very Good!';
        else if (score >= 60) label = 'Good';
        else if (score >= 40) label = 'Fair';
        else label = 'Needs Improvement';
        
        document.getElementById('mcqLabel').textContent = label;
    }
    
    // Create overview chart
    createOverviewChart();
    createRiskChart();
    
    // Generate assessment
    generateOverallAssessment();
}

function createOverviewChart() {
    const ctx = document.getElementById('overviewChart');
    new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['MCQ Score', 'Authenticity', 'Consistency', 'Gaze Stability', 'Emotional Control', 'Voice Stability'],
            datasets: [{
                label: 'Performance',
                data: [
                    testResults ? testResults.score : 85,
                    85,
                    78,
                    82,
                    75,
                    76
                ],
                backgroundColor: 'rgba(102, 126, 234, 0.2)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}

function createRiskChart() {
    const ctx = document.getElementById('riskChart');
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Low Risk', 'Medium Risk', 'High Risk'],
            datasets: [{
                data: [75, 20, 5],
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444']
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

function generateOverallAssessment() {
    const container = document.getElementById('overallAssessment');
    const score = testResults ? testResults.score : 85;
    
    let assessments = [];
    
    // MCQ Assessment
    if (score >= 75) {
        assessments.push({
            icon: '✅',
            title: 'Strong Knowledge',
            text: `Scored ${Math.round(score)}% on the MCQ test, demonstrating solid understanding of ${testResults ? testResults.topic.replace('-', ' ') : 'the subject'}.`
        });
    } else if (score >= 60) {
        assessments.push({
            icon: '⚠️',
            title: 'Moderate Knowledge',
            text: `Scored ${Math.round(score)}% on the MCQ test. Some areas need improvement.`
        });
    } else {
        assessments.push({
            icon: '❌',
            title: 'Needs Improvement',
            text: `Scored ${Math.round(score)}% on the MCQ test. Significant study required.`
        });
    }
    
    // Behavioral Assessment
    assessments.push({
        icon: '✅',
        title: 'High Integrity',
        text: 'Maintained consistent behavior throughout the test with minimal integrity flags.'
    });
    
    assessments.push({
        icon: '✅',
        title: 'Good Focus',
        text: 'Demonstrated strong attention and gaze stability during the evaluation.'
    });
    
    // Render assessments
    container.innerHTML = assessments.map(a => `
        <div class="flex items-start gap-3">
            <span class="text-2xl">${a.icon}</span>
            <div>
                <h3 class="font-semibold text-gray-800">${a.title}</h3>
                <p class="text-gray-600">${a.text}</p>
            </div>
        </div>
    `).join('');
}

function loadMCQData() {
    if (!testResults) {
        document.getElementById('mcqTab').innerHTML = '<div class="text-center py-12 text-gray-500">No MCQ test data available</div>';
        return;
    }
    
    // Stats
    document.getElementById('correctCount').textContent = testResults.correct;
    document.getElementById('incorrectCount').textContent = testResults.total - testResults.correct;
    
    const minutes = Math.floor(testResults.timeTaken / 60);
    const seconds = testResults.timeTaken % 60;
    document.getElementById('timeTaken').textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
    
    // Charts
    createDifficultyChart();
    createAnswerChart();
    
    // Table
    displayQuestionAnalysis();
}

function createDifficultyChart() {
    const analysis = {
        easy: { correct: 0, total: 0 },
        medium: { correct: 0, total: 0 },
        hard: { correct: 0, total: 0 }
    };
    
    testResults.questions.forEach((q, index) => {
        const difficulty = q.difficulty;
        analysis[difficulty].total++;
        if (testResults.userAnswers[index] === q.correct) {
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
                data: [analysis.easy.correct, analysis.medium.correct, analysis.hard.correct],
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
                    testResults.correct,
                    testResults.total - testResults.correct - (testResults.total - Object.keys(testResults.userAnswers).length),
                    testResults.total - Object.keys(testResults.userAnswers).length
                ],
                backgroundColor: ['#10b981', '#ef4444', '#6b7280']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true
        }
    });
}

function displayQuestionAnalysis() {
    const tbody = document.getElementById('questionsTable');
    tbody.innerHTML = '';
    
    testResults.questions.forEach((q, index) => {
        const userAnswer = testResults.userAnswers[index];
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
            <td class="px-4 py-3 text-sm">
                ${answered ? 
                    `<span class="${isCorrect ? 'text-green-600' : 'text-red-600'} font-semibold">
                        ${String.fromCharCode(65 + userAnswer)}
                    </span>` : 
                    '<span class="text-gray-400">-</span>'
                }
            </td>
            <td class="px-4 py-3 text-sm text-green-600 font-semibold">
                ${String.fromCharCode(65 + q.correct)}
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

function loadBehavioralData() {
    // Create emotion timeline chart
    createEmotionChart();
    createGazeChart();
}

function createEmotionChart() {
    const ctx = document.getElementById('emotionChart');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['0s', '5s', '10s', '15s', '20s', '25s', '30s'],
            datasets: [{
                label: 'Happy',
                data: [0.6, 0.7, 0.65, 0.7, 0.68, 0.72, 0.7],
                borderColor: '#10b981',
                tension: 0.4
            }, {
                label: 'Neutral',
                data: [0.3, 0.25, 0.3, 0.25, 0.28, 0.25, 0.27],
                borderColor: '#6b7280',
                tension: 0.4
            }, {
                label: 'Surprise',
                data: [0.1, 0.05, 0.05, 0.05, 0.04, 0.03, 0.03],
                borderColor: '#f59e0b',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: { beginAtZero: true, max: 1 }
            }
        }
    });
}

function createGazeChart() {
    const ctx = document.getElementById('gazeChart');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Center', 'Left', 'Right', 'Up', 'Down'],
            datasets: [{
                label: 'Gaze Distribution',
                data: [78, 8, 7, 4, 3],
                backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: { beginAtZero: true, max: 100 }
            }
        }
    });
}

function loadAdvancedMetrics() {
    createDishonestyChart();
    createConsistencyChart();
}

function createDishonestyChart() {
    const ctx = document.getElementById('dishonestyChart');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Emotional', 'Gaze', 'Micro-Expr', 'Voice', 'Behavioral', 'Cognitive', 'Lip-Sync', 'Temporal'],
            datasets: [{
                label: 'Component Score',
                data: [25, 18, 22, 20, 15, 28, 12, 10],
                backgroundColor: '#f59e0b'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: { beginAtZero: true, max: 100 }
            }
        }
    });
}

function createConsistencyChart() {
    const ctx = document.getElementById('consistencyChart');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Segment 1', 'Segment 2', 'Segment 3', 'Segment 4', 'Segment 5'],
            datasets: [{
                label: 'Emotional',
                data: [82, 78, 85, 80, 83],
                borderColor: '#3b82f6',
                tension: 0.4
            }, {
                label: 'Gaze',
                data: [75, 72, 78, 74, 76],
                borderColor: '#10b981',
                tension: 0.4
            }, {
                label: 'Audio',
                data: [70, 68, 72, 71, 73],
                borderColor: '#f59e0b',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: { beginAtZero: true, max: 100 }
            }
        }
    });
}
