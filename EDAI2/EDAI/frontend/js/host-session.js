/**
 * Host Session - Create and manage evaluation sessions
 */

console.log('=== host-session.js loaded ===');

const API_BASE_URL = 'http://localhost:5050/api';
let sessionId = null;
let roomCode = null;
let candidateStream = null;
let sessionStartTime = null;
let durationInterval = null;
let chunkNumber = 0;
let isRecording = false;

document.addEventListener('DOMContentLoaded', () => {
    console.log('=== DOMContentLoaded event fired ===');
    const btn = document.getElementById('createSessionBtn');
    console.log('Button element:', btn);
    
    if (btn) {
        console.log('Attaching click event listener to button...');
        btn.addEventListener('click', createSession);
        console.log('Event listener attached successfully');
    } else {
        console.error('ERROR: createSessionBtn not found!');
    }
});

async function createSession() {
    console.log('=== CREATE SESSION FUNCTION CALLED ===');
    
    const hostName = document.getElementById('hostName').value.trim();
    const sessionTitle = document.getElementById('sessionTitle').value.trim();
    const sessionType = document.getElementById('sessionType').value;
    
    console.log('Host name:', hostName);
    console.log('Session title:', sessionTitle);
    console.log('Session type:', sessionType);
    
    if (!hostName) {
        alert('Please enter your name');
        return;
    }
    
    // Show loading state
    const btn = document.getElementById('createSessionBtn');
    const originalText = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '⏳ Creating Session...';
    
    try {
        // Generate room code
        roomCode = generateRoomCode();
        console.log('Generated room code:', roomCode);
        
        // Create session in backend
        console.log('Sending request to:', `${API_BASE_URL}/start_session`);
        
        const requestBody = {
            candidate_id: `session_${roomCode}_${Date.now()}`,
            metadata: {
                host_name: hostName,
                session_title: sessionTitle || 'Evaluation Session',
                session_type: sessionType,
                room_code: roomCode,
                created_at: new Date().toISOString()
            }
        };
        console.log('Request body:', JSON.stringify(requestBody, null, 2));
        
        const response = await fetch(`${API_BASE_URL}/start_session`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestBody)
        });
        
        console.log('Response status:', response.status);
        console.log('Response ok:', response.ok);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('Error response:', errorText);
            throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
        }
        
        const data = await response.json();
        console.log('Session created successfully:', data);
        sessionId = data.session_id;
        
        // Generate join link
        const joinLink = `${window.location.origin}/join-session.html?code=${roomCode}`;
        
        // Show waiting screen
        document.getElementById('setupScreen').classList.add('hidden');
        document.getElementById('waitingScreen').classList.remove('hidden');
        
        // Display session info
        document.getElementById('sessionLink').value = joinLink;
        document.getElementById('displaySessionId').textContent = sessionId.substring(0, 16) + '...';
        document.getElementById('displayRoomCode').textContent = roomCode;
        
        // Generate QR code
        console.log('Generating QR code...');
        try {
            if (typeof QRCode !== 'undefined') {
                new QRCode(document.getElementById('qrcode'), {
                    text: joinLink,
                    width: 200,
                    height: 200
                });
                console.log('QR code generated');
            } else {
                console.warn('QRCode library not loaded');
            }
        } catch (qrError) {
            console.error('QR code generation error:', qrError);
            // Continue anyway, QR code is optional
        }
        
        // Start polling for candidate
        console.log('Starting to poll for candidate...');
        startPollingForCandidate();
        
        console.log('Session created successfully!');
        
    } catch (error) {
        console.error('Error creating session:', error);
        alert(`Failed to create session: ${error.message}\n\nPlease check:\n1. Backend is running on port 5050\n2. MongoDB is running\n3. Check browser console for details`);
        
        // Reset button
        btn.disabled = false;
        btn.innerHTML = originalText;
    }
}

function startPollingForCandidate() {
    // Poll every 2 seconds to check if candidate joined
    const pollInterval = setInterval(async () => {
        try {
            // Check localStorage for candidate join signal
            const signals = JSON.parse(localStorage.getItem('session_signals') || '[]');
            const joinSignal = signals.find(s => s.roomCode === roomCode && s.type === 'candidate_joined');
            
            if (joinSignal) {
                clearInterval(pollInterval);
                onCandidateJoined(joinSignal.candidateName, joinSignal.candidateId);
            }
        } catch (error) {
            console.error('Polling error:', error);
        }
    }, 2000);
    
    // Store interval ID for cleanup
    window.pollInterval = pollInterval;
}

function onCandidateJoined(candidateName, candidateId) {
    console.log('Candidate joined:', candidateName);
    
    // Show active session screen
    document.getElementById('waitingScreen').classList.add('hidden');
    document.getElementById('activeScreen').classList.remove('hidden');
    
    // Update candidate info
    document.getElementById('candidateName').textContent = candidateName;
    
    // Start session timer
    sessionStartTime = Date.now();
    startDurationTimer();
    
    // Start monitoring candidate stream
    startMonitoringCandidate(candidateId);
    
    // Auto-start recording
    setTimeout(() => {
        isRecording = true;
        addAlert('Recording started automatically', 'success');
    }, 2000);
}

function startMonitoringCandidate(candidateId) {
    // Listen for candidate video stream
    const checkStream = setInterval(() => {
        const signals = JSON.parse(localStorage.getItem('session_signals') || '[]');
        const streamSignal = signals.find(s => 
            s.roomCode === roomCode && 
            s.type === 'stream_ready' && 
            s.candidateId === candidateId
        );
        
        if (streamSignal) {
            clearInterval(checkStream);
            // In real implementation, receive WebRTC stream
            // For demo, show placeholder
            simulateCandidateVideo();
        }
    }, 1000);
}

function simulateCandidateVideo() {
    // Simulate video monitoring
    const video = document.getElementById('candidateVideo');
    video.style.background = 'linear-gradient(45deg, #1a1a1a, #2a2a2a)';
    video.style.minHeight = '400px';
    
    // Simulate metrics updates
    setInterval(() => {
        if (isRecording) {
            // Update audio level
            const level = Math.random() * 100;
            document.getElementById('audioLevelBar').style.width = level + '%';
            
            // Simulate chunk upload
            if (Math.random() > 0.7) {
                chunkNumber++;
                document.getElementById('chunksUploaded').textContent = chunkNumber;
            }
        }
    }, 1000);
}

function startDurationTimer() {
    durationInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - sessionStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('sessionDuration').textContent = 
            `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    }, 1000);
}

function addAlert(message, type) {
    const container = document.getElementById('alertsContainer');
    if (container.children[0]?.textContent === 'No alerts') {
        container.innerHTML = '';
    }
    
    const alert = document.createElement('div');
    const colors = {
        success: 'text-green-400',
        warning: 'text-yellow-400',
        error: 'text-red-400'
    };
    alert.className = `text-sm ${colors[type] || 'text-gray-400'}`;
    alert.textContent = `${new Date().toLocaleTimeString()}: ${message}`;
    container.insertBefore(alert, container.firstChild);
    
    while (container.children.length > 5) {
        container.removeChild(container.lastChild);
    }
}

async function endSession() {
    if (!confirm('Are you sure you want to end the session and start analysis?')) {
        return;
    }
    
    isRecording = false;
    
    // Clear intervals
    if (durationInterval) clearInterval(durationInterval);
    if (window.pollInterval) clearInterval(window.pollInterval);
    
    // End session in backend
    try {
        await fetch(`${API_BASE_URL}/end_session`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: sessionId })
        });
        
        // Trigger analysis
        await fetch(`${API_BASE_URL}/run_full_analysis/${sessionId}`, {
            method: 'POST'
        });
        
        // Redirect to dashboard
        alert('Session ended! Analysis will be ready in 30-60 seconds.');
        window.location.href = `index.html?session=${sessionId}`;
        
    } catch (error) {
        console.error('Error ending session:', error);
        alert('Session ended but analysis may have failed. Check dashboard.');
        window.location.href = 'index.html';
    }
}

function cancelSession() {
    if (confirm('Cancel this session?')) {
        if (window.pollInterval) clearInterval(window.pollInterval);
        window.location.reload();
    }
}

function copyLink() {
    const link = document.getElementById('sessionLink');
    link.select();
    document.execCommand('copy');
    alert('Link copied to clipboard!');
}

function openMonitoringWindow() {
    window.open(`monitoring.html?session=${sessionId}`, '_blank', 'width=1200,height=800');
}

function sendMessage() {
    const message = prompt('Enter message to send to candidate:');
    if (message) {
        // Send via signaling
        const signals = JSON.parse(localStorage.getItem('session_signals') || '[]');
        signals.push({
            type: 'host_message',
            roomCode: roomCode,
            message: message,
            timestamp: Date.now()
        });
        localStorage.setItem('session_signals', JSON.stringify(signals));
        addAlert('Message sent', 'success');
    }
}

function generateRoomCode() {
    const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    let code = '';
    for (let i = 0; i < 6; i++) {
        code += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    return code;
}

// Make functions globally accessible
window.createSession = createSession;
window.copyLink = copyLink;
window.openMonitoringWindow = openMonitoringWindow;
window.sendMessage = sendMessage;
window.endSession = endSession;
window.cancelSession = cancelSession;
