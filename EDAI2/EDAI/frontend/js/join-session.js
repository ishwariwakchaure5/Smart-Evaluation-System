/**
 * Join Session - Candidate joins and gets recorded
 */

const API_BASE_URL = 'http://localhost:5050/api';
let roomCode = null;
let localStream = null;
let mediaRecorder = null;
let recordedChunks = [];
let sessionId = null;
let chunkNumber = 0;
let sessionStartTime = null;
let durationInterval = null;
let candidateId = null;
let warningCount = 0;
let violations = [];

document.addEventListener('DOMContentLoaded', () => {
    // Get room code from URL
    const params = new URLSearchParams(window.location.search);
    roomCode = params.get('code');
    
    if (roomCode) {
        document.getElementById('displayCode').textContent = roomCode;
    } else {
        alert('Invalid session link');
        return;
    }
    
    document.getElementById('joinBtn').addEventListener('click', joinSession);
});

async function joinSession() {
    const candidateName = document.getElementById('candidateName').value.trim();
    const candidateEmail = document.getElementById('candidateEmail').value.trim();
    
    if (!candidateName) {
        alert('Please enter your name');
        return;
    }
    
    try {
        // Request SCREEN CAPTURE + audio
        localStream = await navigator.mediaDevices.getDisplayMedia({
            video: {
                cursor: 'always',
                displaySurface: 'monitor'
            },
            audio: true
        });
        
        // Generate candidate ID
        candidateId = `candidate_${Date.now()}`;
        
        // Signal to host that candidate joined
        const signals = JSON.parse(localStorage.getItem('session_signals') || '[]');
        signals.push({
            type: 'candidate_joined',
            roomCode: roomCode,
            candidateName: candidateName,
            candidateId: candidateId,
            timestamp: Date.now()
        });
        localStorage.setItem('session_signals', JSON.stringify(signals));
        
        // Show recording screen
        document.getElementById('welcomeScreen').classList.add('hidden');
        document.getElementById('recordingScreen').classList.remove('hidden');
        
        // Display video
        document.getElementById('candidateVideoPreview').srcObject = localStream;
        
        // Enter FULLSCREEN MODE
        await enterFullscreen();
        
        // Prevent exiting fullscreen
        preventFullscreenExit();
        
        // Start recording immediately
        await startRecording();
        
        // Start duration timer
        sessionStartTime = Date.now();
        startDurationTimer();
        
        // Setup controls
        setupControls();
        
        // Listen for host messages
        listenForHostMessages();
        
        // Monitor audio levels
        monitorAudioLevel();
        
    } catch (error) {
        console.error('Error joining session:', error);
        alert('Failed to access camera/microphone. Please allow permissions and try again.');
    }
}

async function startRecording() {
    try {
        mediaRecorder = new MediaRecorder(localStream, {
            mimeType: 'video/webm;codecs=vp8,opus'
        });
        
        recordedChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        };
        
        mediaRecorder.onstop = async () => {
            await uploadChunk();
            // Continue recording if still active
            if (mediaRecorder && localStream.active) {
                recordedChunks = [];
                mediaRecorder.start();
                setTimeout(() => {
                    if (mediaRecorder && mediaRecorder.state === 'recording') {
                        mediaRecorder.stop();
                    }
                }, 5000);
            }
        };
        
        // Start recording in 5-second chunks
        mediaRecorder.start();
        setTimeout(() => {
            if (mediaRecorder && mediaRecorder.state === 'recording') {
                mediaRecorder.stop();
            }
        }, 5000);
        
    } catch (error) {
        console.error('Error starting recording:', error);
    }
}

async function uploadChunk() {
    if (recordedChunks.length === 0) return;
    
    try {
        // Create session if not exists
        if (!sessionId) {
            const response = await fetch(`${API_BASE_URL}/start_session`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    candidate_id: candidateId,
                    metadata: {
                        room_code: roomCode,
                        candidate_name: document.getElementById('candidateName').value,
                        session_type: 'video_call_recording'
                    }
                })
            });
            const data = await response.json();
            sessionId = data.session_id;
        }
        
        // Upload chunk
        const blob = new Blob(recordedChunks, { type: 'video/webm' });
        const formData = new FormData();
        formData.append('session_id', sessionId);
        formData.append('chunk_number', chunkNumber);
        formData.append('timestamp', (Date.now() - sessionStartTime) / 1000);
        formData.append('video', blob, `chunk_${chunkNumber}.webm`);
        
        await fetch(`${API_BASE_URL}/upload_chunk`, {
            method: 'POST',
            body: formData
        });
        
        chunkNumber++;
        document.getElementById('chunksSent').textContent = chunkNumber;
        
    } catch (error) {
        console.error('Error uploading chunk:', error);
    }
}

function setupControls() {
    // Only end session button
    document.getElementById('endSessionBtn').addEventListener('click', endSession);
    
    // Monitor if user stops screen sharing
    localStream.getVideoTracks()[0].addEventListener('ended', () => {
        alert('⚠️ Screen sharing was stopped! The session will end.');
        endSession();
    });
}

function startDurationTimer() {
    durationInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - sessionStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('recordingDuration').textContent = 
            `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    }, 1000);
}

function listenForHostMessages() {
    setInterval(() => {
        const signals = JSON.parse(localStorage.getItem('session_signals') || '[]');
        const message = signals.find(s => 
            s.roomCode === roomCode && 
            s.type === 'host_message' &&
            s.timestamp > (sessionStartTime || 0)
        );
        
        if (message) {
            document.getElementById('hostMessages').classList.remove('hidden');
            document.getElementById('hostMessageText').textContent = message.message;
        }
    }, 2000);
}

function monitorAudioLevel() {
    const audioContext = new AudioContext();
    const analyser = audioContext.createAnalyser();
    const microphone = audioContext.createMediaStreamSource(localStream);
    microphone.connect(analyser);
    analyser.fftSize = 256;
    
    const dataArray = new Uint8Array(analyser.frequencyBinCount);
    
    function updateLevel() {
        analyser.getByteFrequencyData(dataArray);
        const average = dataArray.reduce((a, b) => a + b) / dataArray.length;
        const percentage = Math.min(100, (average / 128) * 100);
        document.getElementById('audioBar').style.width = percentage + '%';
        
        if (localStream.active) {
            requestAnimationFrame(updateLevel);
        }
    }
    
    updateLevel();
}

async function enterFullscreen() {
    try {
        const elem = document.documentElement;
        if (elem.requestFullscreen) {
            await elem.requestFullscreen();
        } else if (elem.webkitRequestFullscreen) {
            await elem.webkitRequestFullscreen();
        } else if (elem.msRequestFullscreen) {
            await elem.msRequestFullscreen();
        }
        console.log('Entered fullscreen mode');
    } catch (error) {
        console.error('Error entering fullscreen:', error);
        alert('Please allow fullscreen mode to continue with the evaluation.');
    }
}

function preventFullscreenExit() {
    // Monitor fullscreen changes
    document.addEventListener('fullscreenchange', handleFullscreenChange);
    document.addEventListener('webkitfullscreenchange', handleFullscreenChange);
    document.addEventListener('mozfullscreenchange', handleFullscreenChange);
    document.addEventListener('MSFullscreenChange', handleFullscreenChange);
    
    // Prevent ESC key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' || e.key === 'Esc' || e.keyCode === 27) {
            e.preventDefault();
            e.stopPropagation();
            
            // Log violation
            warningCount++;
            const violation = {
                type: 'esc_key_pressed',
                timestamp: Date.now(),
                time_elapsed: ((Date.now() - sessionStartTime) / 1000).toFixed(1),
                severity: 'high',
                description: `Attempt ${warningCount}: Pressed ESC key to exit fullscreen`
            };
            violations.push(violation);
            
            // Display warning
            displayWarning(violation);
            
            // Send to backend
            sendViolationToBackend(violation);
            
            alert(`⚠️ WARNING #${warningCount}: ESC key is disabled!\n\nYou cannot exit fullscreen during the evaluation.\n\nThis violation has been recorded.`);
            
            // Re-enter fullscreen if somehow exited
            enterFullscreen();
            return false;
        }
    }, true);
    
    // Prevent F11 key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'F11' || e.keyCode === 122) {
            e.preventDefault();
            
            // Log violation
            warningCount++;
            const violation = {
                type: 'f11_key_pressed',
                timestamp: Date.now(),
                time_elapsed: ((Date.now() - sessionStartTime) / 1000).toFixed(1),
                severity: 'medium',
                description: `Attempt ${warningCount}: Pressed F11 key`
            };
            violations.push(violation);
            
            // Display warning
            displayWarning(violation);
            
            // Send to backend
            sendViolationToBackend(violation);
            
            alert(`⚠️ WARNING #${warningCount}: F11 key is disabled!\n\nThis violation has been recorded.`);
            
            return false;
        }
    }, true);
}

function handleFullscreenChange() {
    const isFullscreen = document.fullscreenElement || 
                        document.webkitFullscreenElement || 
                        document.mozFullScreenElement || 
                        document.msFullscreenElement;
    
    if (!isFullscreen && localStream && localStream.active) {
        // User tried to exit fullscreen - LOG WARNING
        warningCount++;
        const violation = {
            type: 'fullscreen_exit_attempt',
            timestamp: Date.now(),
            time_elapsed: ((Date.now() - sessionStartTime) / 1000).toFixed(1),
            severity: 'high',
            description: `Attempt ${warningCount}: Tried to exit fullscreen mode`
        };
        violations.push(violation);
        
        // Display warning
        displayWarning(violation);
        
        // Send to backend
        sendViolationToBackend(violation);
        
        // Show alert
        alert(`⚠️ WARNING #${warningCount}: Fullscreen mode is required for this evaluation!\n\nThis violation has been recorded.\n\nRe-entering fullscreen...`);
        
        // Force back to fullscreen
        setTimeout(() => {
            enterFullscreen();
        }, 100);
    }
}

function displayWarning(violation) {
    // Update warning counter in UI
    const warningBadge = document.getElementById('warningCount');
    if (warningBadge) {
        warningBadge.textContent = warningCount;
        warningBadge.classList.remove('hidden');
    }
    
    // Add to violations list
    const violationsList = document.getElementById('violationsList');
    if (violationsList) {
        const violationItem = document.createElement('div');
        violationItem.className = 'bg-red-900/50 border border-red-700 rounded-lg p-3 mb-2 animate-pulse';
        violationItem.innerHTML = `
            <div class="flex items-start gap-3">
                <svg class="w-5 h-5 text-red-400 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd"></path>
                </svg>
                <div class="flex-1">
                    <div class="font-semibold text-red-400">Warning #${warningCount}</div>
                    <div class="text-sm text-gray-300">${violation.description}</div>
                    <div class="text-xs text-gray-400 mt-1">Time: ${violation.time_elapsed}s</div>
                </div>
            </div>
        `;
        violationsList.insertBefore(violationItem, violationsList.firstChild);
        
        // Remove animation after 2 seconds
        setTimeout(() => {
            violationItem.classList.remove('animate-pulse');
        }, 2000);
    }
    
    // Show warning banner
    const warningBanner = document.getElementById('warningBanner');
    if (warningBanner) {
        warningBanner.classList.remove('hidden');
        warningBanner.innerHTML = `
            <div class="flex items-center gap-3">
                <svg class="w-6 h-6 text-red-400 animate-pulse" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd"></path>
                </svg>
                <div class="flex-1">
                    <div class="font-bold">⚠️ ${warningCount} Violation(s) Detected!</div>
                    <div class="text-sm">All attempts to exit fullscreen are being recorded and reported.</div>
                </div>
            </div>
        `;
    }
}

async function sendViolationToBackend(violation) {
    if (!sessionId) return;
    
    try {
        await fetch(`${API_BASE_URL}/live_proctoring_event`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                event_type: violation.type,
                timestamp: (Date.now() - sessionStartTime) / 1000,
                severity: violation.severity,
                description: violation.description,
                metadata: {
                    warning_number: warningCount,
                    total_violations: violations.length
                }
            })
        });
        console.log('Violation sent to backend:', violation);
    } catch (error) {
        console.error('Error sending violation:', error);
    }
}

async function endSession() {
    if (!confirm('Are you sure you want to end the session?')) {
        return;
    }
    
    // Stop recording
    if (mediaRecorder && mediaRecorder.state === 'recording') {
        mediaRecorder.stop();
    }
    
    // Stop all tracks
    if (localStream) {
        localStream.getTracks().forEach(track => track.stop());
    }
    
    // Clear interval
    if (durationInterval) {
        clearInterval(durationInterval);
    }
    
    // End session in backend
    if (sessionId) {
        try {
            await fetch(`${API_BASE_URL}/end_session`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: sessionId })
            });
        } catch (error) {
            console.error('Error ending session:', error);
        }
    }
    
    // Exit fullscreen
    if (document.exitFullscreen) {
        document.exitFullscreen();
    } else if (document.webkitExitFullscreen) {
        document.webkitExitFullscreen();
    } else if (document.msExitFullscreen) {
        document.msExitFullscreen();
    }
    
    // Show thank you message
    alert('Thank you! Your session has been recorded and will be analyzed.');
    window.close();
}
