/**
 * Main Dashboard Controller
 * Orchestrates data loading, chart updates, and UI interactions
 */

let currentSessionId = null;
let summaryData = null;
let timelineData = null;

// Initialize dashboard on page load
document.addEventListener('DOMContentLoaded', () => {
    // Setup dark mode first
    setupDarkMode();
    initializeDashboard();
    setupEventListeners();
    loadSessions();
    loadDefaultSession();
});

function initializeDashboard() {
    // Initialize all charts
    initDissonanceChart();
    initGazeChart();
    initGazeHeatmap();
    initEmotionTimelineChart();
    initAudioVisualChart();
    initCognitiveLoadChart();
    initLipSyncChart();
    
    // Setup navigation
    setupNavigation();
}

function setupEventListeners() {
    // Session selector
    const sessionSelector = document.getElementById('sessionSelector');
    if (sessionSelector) {
        sessionSelector.addEventListener('change', (e) => {
            const sessionId = e.target.value;
            if (sessionId) {
                loadSession(sessionId);
            }
        });
    }

    // Refresh sessions button
    const refreshSessions = document.getElementById('refreshSessions');
    if (refreshSessions) {
        refreshSessions.addEventListener('click', () => {
            console.log('Refresh button clicked');
            loadSessions();
        });
    }

    // Download buttons
    const downloadPDF = document.getElementById('downloadPDF');
    if (downloadPDF) {
        downloadPDF.addEventListener('click', () => downloadPDFReport());
    }

    const downloadCSV = document.getElementById('downloadCSV');
    if (downloadCSV) {
        downloadCSV.addEventListener('click', () => downloadCSVData());
    }
}

function setupDarkMode() {
    const darkModeToggle = document.getElementById('darkModeToggle');
    const darkIcon = document.getElementById('darkIcon');
    const lightIcon = document.getElementById('lightIcon');
    
    if (!darkModeToggle || !darkIcon || !lightIcon) {
        console.warn('Dark mode toggle elements not found');
        return;
    }
    
    // Check for saved theme preference or default to light mode
    const savedTheme = localStorage.getItem('darkMode');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const isDark = savedTheme === 'true' || (savedTheme === null && prefersDark);
    
    // Apply initial theme
    if (isDark) {
        document.documentElement.classList.add('dark');
        darkIcon.classList.remove('hidden');
        lightIcon.classList.add('hidden');
    } else {
        document.documentElement.classList.remove('dark');
        darkIcon.classList.add('hidden');
        lightIcon.classList.remove('hidden');
    }
    
    // Add click event listener
    darkModeToggle.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        
        const isDarkMode = document.documentElement.classList.toggle('dark');
        localStorage.setItem('darkMode', isDarkMode);
        
        // Update icons
        if (isDarkMode) {
            darkIcon.classList.remove('hidden');
            lightIcon.classList.add('hidden');
        } else {
            darkIcon.classList.add('hidden');
            lightIcon.classList.remove('hidden');
        }
        
        // Update all charts if they exist
        if (typeof updateAllCharts === 'function') {
            updateAllCharts();
        }
        
        console.log('Dark mode:', isDarkMode ? 'enabled' : 'disabled');
    });
    
    console.log('Dark mode toggle initialized');
}

function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const section = link.getAttribute('data-section');
            
            // Update active state
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            // Show section
            showSection(section);
        });
    });
}

function showSection(sectionName) {
    const sections = document.querySelectorAll('.section-content');
    sections.forEach(section => {
        section.classList.add('hidden');
    });
    
    const targetSection = document.getElementById(sectionName);
    if (targetSection) {
        targetSection.classList.remove('hidden');
    }
}

async function loadSessions() {
    console.log('loadSessions() called');
    try {
        const sessions = await apiService.getSessions();
        console.log('Sessions received:', sessions);
        
        const sessionSelector = document.getElementById('sessionSelector');
        
        if (!sessionSelector) {
            console.error('Session selector not found');
            return;
        }
        
        // Clear existing options except the first one
        sessionSelector.innerHTML = '<option value="">Select Session</option>';
        
        if (sessions.length === 0) {
            sessionSelector.innerHTML += '<option value="" disabled>No sessions available</option>';
            showMessage('No sessions found. Start an evaluation first.', 'info');
            return;
        }
        
        // Filter to show only demo sessions
        const demoSessions = sessions.filter(s => 
            s.session_id === 'demo_pass_001' || 
            s.session_id === 'demo_fail_001' ||
            s.candidate_id === 'Sai_Watile_PASS' ||
            s.candidate_id === 'Aayush_FAIL'
        );
        
        if (demoSessions.length > 0) {
            demoSessions.forEach(demoSession => {
                const option = document.createElement('option');
                option.value = demoSession.session_id;
            
            // Format date as DD/MM/YYYY, HH:MM AM/PM
            let formattedDate = 'Unknown';
            if (demoSession.started_at) {
                const date = new Date(demoSession.started_at);
                const day = String(date.getDate()).padStart(2, '0');
                const month = String(date.getMonth() + 1).padStart(2, '0');
                const year = date.getFullYear();
                let hours = date.getHours();
                const minutes = String(date.getMinutes()).padStart(2, '0');
                const ampm = hours >= 12 ? 'PM' : 'AM';
                hours = hours % 12 || 12;
                formattedDate = `${day}/${month}/${year}, ${hours}:${minutes} ${ampm}`;
            }
            
            // Format candidate name - remove _PASS or _FAIL suffix and replace underscores
            let candidateName = demoSession.candidate_id || 'Demo';
            candidateName = candidateName.replace('_PASS', '').replace('_FAIL', '').replace(/_/g, ' ');
            
            const status = demoSession.status || 'unknown';
            
            // Show if session is ready for viewing
            const statusIcon = status === 'completed' ? '✓' : '⏳';
            
                option.textContent = `${statusIcon} ${candidateName} - ${formattedDate}`;
                sessionSelector.appendChild(option);
            });
            
            console.log(`${demoSessions.length} demo session(s) loaded into dropdown`);
            showMessage(`${demoSessions.length} demo session(s) loaded`, 'success');
        } else {
            sessionSelector.innerHTML += '<option value="" disabled>No demo sessions available</option>';
            showMessage('Demo sessions not found', 'info');
        }
    } catch (error) {
        console.error('Error loading sessions:', error);
        showMessage('Failed to load sessions. Check console for details.', 'error');
    }
}

async function loadDefaultSession() {
    // Try to load from URL parameter or localStorage
    const urlParams = new URLSearchParams(window.location.search);
    const sessionId = urlParams.get('session') || localStorage.getItem('lastSessionId');
    
    if (sessionId) {
        // Set the dropdown value
        const sessionSelector = document.getElementById('sessionSelector');
        if (sessionSelector) {
            sessionSelector.value = sessionId;
        }
        await loadSession(sessionId);
    } else {
        // Show message to select a session
        showMessage('Please select a session from the dropdown', 'info');
    }
}

async function loadSession(sessionId) {
    if (!sessionId) {
        showMessage('Invalid session ID', 'error');
        return;
    }
    
    currentSessionId = sessionId;
    localStorage.setItem('lastSessionId', sessionId);
    
    showLoading(true);
    
    try {
        // Fetch summary and timeline in parallel
        [summaryData, timelineData] = await Promise.all([
            apiService.getSummary(sessionId),
            apiService.getTimeline(sessionId)
        ]);
        
        // Update UI
        updateOverviewCards(summaryData);
        updateBehaviorInsights(summaryData);
        updateFlagsTable(timelineData);
        
        // Update all charts
        updateAllCharts();
        
        showMessage('Session loaded successfully', 'success');
    } catch (error) {
        console.error('Error loading session:', error);
        
        // Show helpful message with action button
        showAnalysisNeededMessage(sessionId);
    } finally {
        showLoading(false);
    }
}

function showAnalysisNeededMessage(sessionId) {
    const message = document.createElement('div');
    message.className = 'fixed top-20 right-6 bg-yellow-500 text-white px-6 py-4 rounded-lg shadow-lg z-50 max-w-md';
    message.innerHTML = `
        <div class="flex items-start">
            <div class="flex-1">
                <h4 class="font-bold mb-2">⚠️ Analysis Required</h4>
                <p class="text-sm mb-3">This session hasn't been analyzed yet. Click below to run analysis.</p>
                <button onclick="runAnalysis('${sessionId}')" class="bg-white text-yellow-700 px-4 py-2 rounded font-semibold hover:bg-gray-100 transition-colors">
                    Run Analysis Now
                </button>
            </div>
            <button onclick="this.parentElement.parentElement.remove()" class="ml-4 text-white hover:text-gray-200">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                </svg>
            </button>
        </div>
    `;
    document.body.appendChild(message);
    
    // Auto-remove after 10 seconds
    setTimeout(() => {
        if (message.parentElement) {
            message.remove();
        }
    }, 10000);
}

async function runAnalysis(sessionId) {
    showLoading(true);
    showMessage('Starting analysis... This may take 30-60 seconds.', 'info');
    
    try {
        const response = await fetch(`${apiService.API_BASE_URL || 'http://localhost:5050/api'}/run_full_analysis/${sessionId}`, {
            method: 'POST'
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.message || 'Analysis failed');
        }
        
        const data = await response.json();
        showMessage('Analysis started! Please wait 30-60 seconds, then reload the session.', 'success');
        
        // Auto-reload after 45 seconds
        setTimeout(() => {
            showMessage('Reloading session data...', 'info');
            loadSession(sessionId);
        }, 45000);
        
    } catch (error) {
        console.error('Error running analysis:', error);
        showMessage(`Analysis failed: ${error.message}`, 'error');
    } finally {
        showLoading(false);
    }
}

// Make runAnalysis available globally
window.runAnalysis = runAnalysis;

function updateOverviewCards(summary) {
    // Candidate info
    const candidateId = document.getElementById('candidateId');
    const sessionId = document.getElementById('sessionId');
    const sessionDuration = document.getElementById('sessionDuration');
    
    if (candidateId) candidateId.textContent = summary.candidate_id || '-';
    if (sessionId) sessionId.textContent = currentSessionId || '-';
    if (sessionDuration) {
        const duration = summary.metrics?.total_duration || 0;
        sessionDuration.textContent = formatDuration(duration);
    }
    
    // Metrics summary
    const authenticityScore = document.getElementById('authenticityScore');
    const cheatingScore = document.getElementById('cheatingScore');
    const lipSyncScore = document.getElementById('lipSyncScore');
    
    const authScore = summary.summary?.authenticity_score || 0;
    const cheatScore = summary.summary?.cheating_suspicion_score || 0;
    const lipSync = summary.summary?.authenticity_score || 0; // Using authenticity as proxy
    
    if (authenticityScore) {
        authenticityScore.textContent = formatScore(authScore);
        authenticityScore.className = `font-bold ${getScoreClass(authScore)}`;
    }
    if (cheatingScore) {
        cheatingScore.textContent = formatScore(cheatScore);
        cheatingScore.className = `font-bold ${getScoreClass(1 - cheatScore)}`; // Invert for display
    }
    if (lipSyncScore) {
        lipSyncScore.textContent = formatScore(lipSync);
        lipSyncScore.className = `font-bold ${getScoreClass(lipSync)}`;
    }
    
    // Flags summary
    const totalFlags = document.getElementById('totalFlags');
    const criticalFlags = document.getElementById('criticalFlags');
    const highFlags = document.getElementById('highFlags');
    
    const total = summary.summary?.total_flags || 0;
    const critical = summary.summary?.critical_flags || 0;
    const high = (summary.summary?.total_flags || 0) - critical;
    
    if (totalFlags) totalFlags.textContent = total;
    if (criticalFlags) criticalFlags.textContent = critical;
    if (highFlags) highFlags.textContent = high;
}

function updateBehaviorInsights(summary) {
    const insightsContainer = document.getElementById('behaviorInsights');
    if (!insightsContainer) return;
    
    const metrics = summary.metrics || {};
    const summaryData = summary.summary || {};
    
    let insightsHTML = '';
    
    // Add PASS/FAIL status if available
    if (summaryData.evaluation_result) {
        const isPassed = summaryData.evaluation_result === 'PASS';
        const overallScore = summaryData.overall_score || 0;
        const bgColor = isPassed ? 'bg-green-100 dark:bg-green-900/30 border-green-500' : 'bg-red-100 dark:bg-red-900/30 border-red-500';
        const textColor = isPassed ? 'text-green-800 dark:text-green-300' : 'text-red-800 dark:text-red-300';
        const icon = isPassed ? '✓' : '✗';
        
        insightsHTML += `<div class="mb-6 p-4 ${bgColor} border-2 rounded-lg">
            <div class="flex items-center justify-between">
                <div>
                    <h3 class="text-2xl font-bold ${textColor}">${icon} ${summaryData.evaluation_result}</h3>
                    <p class="text-sm ${textColor} mt-1">Overall Score: ${formatScore(overallScore)}</p>
                </div>
                <div class="text-4xl ${textColor}">${icon}</div>
            </div>
            ${summaryData.fail_reasons && summaryData.fail_reasons.length > 0 ? `
                <div class="mt-3 pt-3 border-t border-current/20">
                    <p class="text-sm font-semibold ${textColor} mb-2">Issues Detected:</p>
                    <ul class="text-sm ${textColor} space-y-1">
                        ${summaryData.fail_reasons.map(reason => `<li>• ${reason}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
        </div>`;
    }
    
    // Behavioral interpretation
    const avgDissonance = metrics.avg_emotional_dissonance || 0;
    const avgCognitiveLoad = metrics.avg_cognitive_load || 0;
    const avgStress = metrics.avg_stress || 0;
    
    insightsHTML += `<div class="mb-4">
        <h4 class="font-semibold text-gray-800 dark:text-white mb-2">Behavioral Interpretation</h4>
        <p class="text-sm">The candidate showed ${avgDissonance > 0.5 ? 'high' : avgDissonance > 0.3 ? 'moderate' : 'low'} emotional dissonance 
        between visual and audio expressions, indicating ${avgDissonance > 0.5 ? 'potential inconsistency' : 'good alignment'} in communication.</p>
    </div>`;
    
    // Stress/resilience patterns
    insightsHTML += `<div class="mb-4">
        <h4 class="font-semibold text-gray-800 dark:text-white mb-2">Stress & Resilience Patterns</h4>
        <p class="text-sm">Average stress level: ${formatScore(avgStress)}. 
        ${avgStress > 0.6 ? 'High stress detected throughout the session.' : avgStress > 0.4 ? 'Moderate stress levels observed.' : 'Low stress, indicating good composure.'}</p>
    </div>`;
    
    // Emotional trends
    insightsHTML += `<div class="mb-4">
        <h4 class="font-semibold text-gray-800 dark:text-white mb-2">Emotional Trends</h4>
        <p class="text-sm">Cognitive load averaged ${formatScore(avgCognitiveLoad)}, suggesting 
        ${avgCognitiveLoad > 0.6 ? 'high mental effort' : avgCognitiveLoad > 0.4 ? 'moderate engagement' : 'comfortable task difficulty'}.</p>
    </div>`;
    
    // Synchronization
    const authenticity = summaryData.authenticity_score || 0;
    insightsHTML += `<div class="mb-4">
        <h4 class="font-semibold text-gray-800 dark:text-white mb-2">Synchronization Analysis</h4>
        <p class="text-sm">Voice-face synchronization integrity: ${formatScore(authenticity)}. 
        ${authenticity > 0.8 ? 'Excellent alignment detected.' : authenticity > 0.6 ? 'Good synchronization.' : 'Some anomalies detected.'}</p>
    </div>`;
    
    // Proctoring issues
    const totalFlags = summaryData.total_flags || 0;
    insightsHTML += `<div class="mb-4">
        <h4 class="font-semibold text-gray-800 dark:text-white mb-2">Proctoring Status</h4>
        <p class="text-sm">${totalFlags === 0 ? 'No integrity flags detected.' : `${totalFlags} proctoring event${totalFlags > 1 ? 's' : ''} flagged during the session.`}</p>
    </div>`;
    
    insightsContainer.innerHTML = insightsHTML;
}

function updateFlagsTable(timeline) {
    const tbody = document.getElementById('flagsTableBody');
    if (!tbody) return;
    
    const flags = timeline.integrity_flags || [];
    
    if (flags.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="px-4 py-8 text-center">No flags detected</td></tr>';
        return;
    }
    
    tbody.innerHTML = flags.map(flag => {
        const timestamp = formatTime(flag.timestamp || 0);
        const type = flag.flag_type || 'unknown';
        const severity = flag.severity || 'low';
        const description = flag.description || 'No description';
        
        const severityClass = severity === 'critical' || severity === 'high' ? 
            'severity-high' : severity === 'medium' ? 'severity-medium' : 'severity-low';
        
        return `
            <tr class="border-b border-gray-200 dark:border-gray-700">
                <td class="px-4 py-3">${timestamp}</td>
                <td class="px-4 py-3">${type.replace(/_/g, ' ').toUpperCase()}</td>
                <td class="px-4 py-3"><span class="${severityClass}">${severity.toUpperCase()}</span></td>
                <td class="px-4 py-3">${description}</td>
            </tr>
        `;
    }).join('');
}

function updateAllCharts() {
    if (!summaryData || !timelineData) return;
    
    updateDissonanceChart(timelineData);
    updateGazeChart(timelineData);
    updateEmotionTimelineChart(timelineData);
    updateAudioVisualChart(timelineData);
    updateCognitiveLoadChart(timelineData);
    updateLipSyncChart(summaryData, timelineData);
    createAudioProsodyChart(timelineData);
}

function formatScore(score) {
    return (score * 100).toFixed(1) + '%';
}

function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}m ${secs}s`;
}

function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

function getScoreClass(score) {
    if (score >= 0.8) return 'score-excellent';
    if (score >= 0.6) return 'score-good';
    if (score >= 0.4) return 'score-moderate';
    return 'score-poor';
}

function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.toggle('hidden', !show);
    }
}

function showMessage(message, type = 'info') {
    // Simple toast notification (can be enhanced)
    const colors = {
        success: 'bg-green-500',
        error: 'bg-red-500',
        info: 'bg-blue-500'
    };
    
    const toast = document.createElement('div');
    toast.className = `fixed top-20 right-6 ${colors[type] || colors.info} text-white px-6 py-3 rounded-lg shadow-lg z-50`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function downloadPDFReport() {
    if (!currentSessionId) {
        showMessage('No session selected', 'error');
        return;
    }
    
    // In production, this would call a backend endpoint to generate PDF
    showMessage('PDF generation not yet implemented. Use browser print function.', 'info');
    window.print();
}

function downloadCSVData() {
    if (!summaryData || !timelineData) {
        showMessage('No data available', 'error');
        return;
    }
    
    // Generate CSV from timeline data
    const fusionResults = timelineData.fusion_results || [];
    let csv = 'Timestamp,Emotional Dissonance,Cognitive Load,Stress Level,Anxiety Level,Gaze Stability,Behavioral Risk\n';
    
    fusionResults.forEach(result => {
        csv += `${result.timestamp || 0},${result.emotional_dissonance || 0},${result.cognitive_load || 0},${result.stress_level || 0},${result.anxiety_level || 0},${result.gaze_stability || 0},${result.behavioral_risk || 0}\n`;
    });
    
    // Download
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `neuroeval_session_${currentSessionId}_${Date.now()}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
    
    showMessage('CSV downloaded successfully', 'success');
}

