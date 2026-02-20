/**
 * MCQ Test Logic
 * Handles test flow, video recording, and submission
 */

let currentQuestion = 0;
let questions = [];
let userAnswers = {};
let testStartTime = null;
let timerInterval = null;
let videoStream = null;
let mediaRecorder = null;
let recordedChunks = [];
let sessionId = null;
let topic = null;
let difficulty = null;

// Initialize test
document.addEventListener('DOMContentLoaded', async () => {
    // Get parameters
    const urlParams = new URLSearchParams(window.location.search);
    sessionId = urlParams.get('session') || sessionStorage.getItem('testSessionId');
    topic = urlParams.get('topic') || sessionStorage.getItem('testTopic');
    difficulty = urlParams.get('difficulty') || sessionStorage.getItem('testDifficulty');
    
    if (!topic || !difficulty) {
        alert('Invalid test parameters');
        window.location.href = 'topic-selection.html';
        return;
    }
    
    // Update UI
    document.getElementById('sessionId').textContent = sessionId;
    document.getElementById('topicTitle').textContent = formatTopicName(topic);
    
    // Generate questions
    questions = generateQuestions(topic, difficulty);
    
    // Initialize video
    await initializeVideo();
    
    // Start recording
    startRecording();
    
    // Load first question
    loadQuestion(0);
    
    // Start timer
    startTimer(45 * 60); // 45 minutes
    
    // Setup event listeners
    setupEventListeners();
    
    // Generate question navigator
    generateQuestionNav();
});

function formatTopicName(topic) {
    return topic.split('-').map(word => 
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ') + ' Test';
}

async function initializeVideo() {
    try {
        videoStream = await navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480 },
            audio: true
        });
        document.getElementById('videoPreview').srcObject = videoStream;
    } catch (error) {
        console.error('Error accessing camera:', error);
        alert('Camera access is required for this test');
    }
}

function startRecording() {
    if (!videoStream) return;
    
    mediaRecorder = new MediaRecorder(videoStream, {
        mimeType: 'video/webm;codecs=vp8,opus'
    });
    
    mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
            recordedChunks.push(event.data);
        }
    };
    
    mediaRecorder.start(5000); // Record in 5-second chunks
}

function loadQuestion(index) {
    if (index < 0 || index >= questions.length) return;
    
    currentQuestion = index;
    const question = questions[index];
    
    // Update question display
    document.getElementById('currentQ').textContent = index + 1;
    document.getElementById('qNum').textContent = index + 1;
    document.getElementById('questionText').textContent = question.question;
    document.getElementById('difficulty').textContent = question.difficulty.toUpperCase();
    document.getElementById('difficulty').className = `px-3 py-1 rounded-full text-sm font-semibold ${
        question.difficulty === 'easy' ? 'bg-green-100 text-green-800' :
        question.difficulty === 'medium' ? 'bg-yellow-100 text-yellow-800' :
        'bg-red-100 text-red-800'
    }`;
    
    // Load options
    const container = document.getElementById('optionsContainer');
    container.innerHTML = '';
    
    question.options.forEach((option, i) => {
        const div = document.createElement('div');
        div.className = `option-card border-2 border-gray-300 rounded-lg p-4 ${
            userAnswers[index] === i ? 'selected' : ''
        }`;
        div.innerHTML = `
            <div class="flex items-center">
                <span class="font-bold mr-3">${String.fromCharCode(65 + i)}.</span>
                <span>${option}</span>
            </div>
        `;
        div.onclick = () => selectOption(i);
        container.appendChild(div);
    });
    
    // Update navigation buttons
    document.getElementById('prevBtn').disabled = index === 0;
    document.getElementById('nextBtn').style.display = index === questions.length - 1 ? 'none' : 'block';
    document.getElementById('submitBtn').style.display = index === questions.length - 1 ? 'block' : 'none';
    
    // Update progress
    updateProgress();
}

function selectOption(optionIndex) {
    userAnswers[currentQuestion] = optionIndex;
    
    // Update UI
    document.querySelectorAll('.option-card').forEach((card, i) => {
        if (i === optionIndex) {
            card.classList.add('selected');
        } else {
            card.classList.remove('selected');
        }
    });
    
    // Update question navigator
    updateQuestionNav();
    updateProgress();
}

function setupEventListeners() {
    document.getElementById('prevBtn').addEventListener('click', () => {
        loadQuestion(currentQuestion - 1);
    });
    
    document.getElementById('nextBtn').addEventListener('click', () => {
        loadQuestion(currentQuestion + 1);
    });
    
    document.getElementById('submitBtn').addEventListener('click', () => {
        showSubmitModal();
    });
    
    document.getElementById('cancelSubmit').addEventListener('click', () => {
        document.getElementById('submitModal').classList.add('hidden');
    });
    
    document.getElementById('confirmSubmit').addEventListener('click', () => {
        submitTest();
    });
}

function generateQuestionNav() {
    const container = document.getElementById('questionNav');
    container.innerHTML = '';
    
    questions.forEach((q, index) => {
        const btn = document.createElement('button');
        btn.className = 'w-10 h-10 rounded-lg font-semibold text-sm transition';
        btn.textContent = index + 1;
        btn.onclick = () => loadQuestion(index);
        container.appendChild(btn);
    });
    
    updateQuestionNav();
}

function updateQuestionNav() {
    const buttons = document.querySelectorAll('#questionNav button');
    buttons.forEach((btn, index) => {
        if (index === currentQuestion) {
            btn.className = 'w-10 h-10 rounded-lg font-semibold text-sm transition bg-blue-600 text-white';
        } else if (userAnswers[index] !== undefined) {
            btn.className = 'w-10 h-10 rounded-lg font-semibold text-sm transition bg-green-600 text-white';
        } else {
            btn.className = 'w-10 h-10 rounded-lg font-semibold text-sm transition bg-gray-600 text-white hover:bg-gray-500';
        }
    });
}

function updateProgress() {
    const answered = Object.keys(userAnswers).length;
    document.getElementById('answered').textContent = answered;
    document.getElementById('progressBar').style.width = `${(answered / questions.length) * 100}%`;
}

function startTimer(seconds) {
    testStartTime = Date.now();
    let remaining = seconds;
    
    function updateTimer() {
        const minutes = Math.floor(remaining / 60);
        const secs = remaining % 60;
        document.getElementById('timer').textContent = 
            `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        
        if (remaining <= 0) {
            clearInterval(timerInterval);
            alert('Time is up! Submitting test...');
            submitTest();
        }
        
        remaining--;
    }
    
    updateTimer();
    timerInterval = setInterval(updateTimer, 1000);
}

function showSubmitModal() {
    const answered = Object.keys(userAnswers).length;
    document.getElementById('modalAnswered').textContent = answered;
    document.getElementById('submitModal').classList.remove('hidden');
}

async function submitTest() {
    // Stop timer
    clearInterval(timerInterval);
    
    // Stop recording
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
    }
    
    // Calculate score
    let correct = 0;
    questions.forEach((q, index) => {
        if (userAnswers[index] === q.correct) {
            correct++;
        }
    });
    
    const score = (correct / questions.length) * 100;
    const timeTaken = Math.floor((Date.now() - testStartTime) / 1000);
    
    // Store results
    const results = {
        sessionId,
        topic,
        difficulty,
        questions,
        userAnswers,
        score,
        correct,
        total: questions.length,
        timeTaken,
        timestamp: new Date().toISOString()
    };
    
    sessionStorage.setItem('testResults', JSON.stringify(results));
    
    // Navigate to results page
    window.location.href = `test-results.html?session=${sessionId}`;
}
