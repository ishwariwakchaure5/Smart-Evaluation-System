/**
 * API Service Module for NeuroEval Dashboard
 * Handles all API communication with the backend
 */

const API_BASE_URL = 'http://localhost:5050/api';

class APIService {
    /**
     * Get session summary
     * @param {string} sessionId - Session ID
     * @returns {Promise<Object>} Summary data
     */
    async getSummary(sessionId) {
        try {
            const response = await fetch(`${API_BASE_URL}/get_summary/${sessionId}`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();
            // Backend returns: { status: "success", summary: {...}, metrics: {...} }
            // Return the whole data object (excluding status)
            const { status, ...summaryData } = data;
            return summaryData;
        } catch (error) {
            console.error('Error fetching summary:', error);
            throw error;
        }
    }

    /**
     * Get timeline data for session
     * @param {string} sessionId - Session ID
     * @returns {Promise<Object>} Timeline data
     */
    async getTimeline(sessionId) {
        try {
            const response = await fetch(`${API_BASE_URL}/get_timeline/${sessionId}`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();
            // Backend returns: { status: "success", fusion_results: [...], integrity_flags: [...], ... }
            // Return the whole data object (excluding status)
            const { status, ...timelineData } = data;
            return timelineData;
        } catch (error) {
            console.error('Error fetching timeline:', error);
            throw error;
        }
    }

    /**
     * Get heatmap data for gaze analysis
     * @param {string} sessionId - Session ID
     * @returns {Promise<Object>} Heatmap data
     */
    async getHeatmap(sessionId) {
        try {
            // This endpoint may not exist yet, so we'll derive from timeline
            const timeline = await this.getTimeline(sessionId);
            // Process gaze data into heatmap format
            return this._processGazeHeatmap(timeline);
        } catch (error) {
            console.error('Error fetching heatmap:', error);
            throw error;
        }
    }

    /**
     * Process gaze data into heatmap format
     * @param {Object} timeline - Timeline data
     * @returns {Object} Heatmap data
     */
    _processGazeHeatmap(timeline) {
        const gazeData = timeline.fusion_results || [];
        const heatmap = {
            center: 0,
            left: 0,
            right: 0,
            up: 0,
            down: 0,
            offscreen: 0
        };

        gazeData.forEach(result => {
            const gazePattern = result.gaze_pattern || 'center';
            if (heatmap.hasOwnProperty(gazePattern)) {
                heatmap[gazePattern]++;
            }
        });

        return heatmap;
    }

    /**
     * Get list of available sessions
     * @returns {Promise<Array>} List of sessions
     */
    async getSessions() {
        try {
            const response = await fetch(`${API_BASE_URL}/sessions`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();
            return data.sessions || [];
        } catch (error) {
            console.error('Error fetching sessions:', error);
            return [];
        }
    }

    /**
     * Check system status
     * @returns {Promise<Object>} System status
     */
    async systemCheck() {
        try {
            const response = await fetch(`${API_BASE_URL}/system_check`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('Error checking system:', error);
            throw error;
        }
    }
}

// Export singleton instance
const apiService = new APIService();


