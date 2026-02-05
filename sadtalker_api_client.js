/**
 * SadTalker API Client
 * Provides methods to interact with the SadTalker backend API
 */

class SadTalkerAPIClient {
    constructor(baseURL = 'http://localhost:5000') {
        this.baseURL = baseURL;
        this.jobId = null;
        this.pollInterval = null;
    }

    /**
     * Check if the API server is healthy
     */
    async checkHealth() {
        try {
            const response = await fetch(`${this.baseURL}/health`);
            return response.ok;
        } catch (error) {
            console.error('Health check failed:', error);
            return false;
        }
    }

    /**
     * Get API configuration
     */
    async getConfig() {
        try {
            const response = await fetch(`${this.baseURL}/api/config`);
            if (!response.ok) throw new Error('Failed to get config');
            return await response.json();
        } catch (error) {
            console.error('Error getting config:', error);
            throw error;
        }
    }

    /**
     * Submit a job to generate lip-synced video
     * @param {File} imageFile - The image file
     * @param {File} audioFile - The audio file
     * @param {Object} options - Additional options
     * @returns {Promise<string>} Job ID
     */
    async generateLipSync(imageFile, audioFile, options = {}) {
        try {
            const formData = new FormData();
            formData.append('image', imageFile);
            formData.append('audio', audioFile);
            
            if (options.stillMode !== undefined) {
                formData.append('still_mode', options.stillMode.toString());
            }

            const response = await fetch(`${this.baseURL}/api/generate`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to generate video');
            }

            const data = await response.json();
            this.jobId = data.job_id;
            return data.job_id;
        } catch (error) {
            console.error('Error generating lip sync:', error);
            throw error;
        }
    }

    /**
     * Get the status of a job
     * @param {string} jobId - The job ID
     * @returns {Promise<Object>} Job status object
     */
    async getJobStatus(jobId) {
        try {
            const response = await fetch(`${this.baseURL}/api/status/${jobId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to get job status');
            }

            return await response.json();
        } catch (error) {
            console.error('Error getting job status:', error);
            throw error;
        }
    }

    /**
     * Poll job status until completion
     * @param {string} jobId - The job ID
     * @param {Function} onProgress - Callback for progress updates
     * @param {number} interval - Poll interval in ms
     * @param {number} timeout - Max timeout in ms
     * @returns {Promise<Object>} Final job status
     */
    async pollJobStatus(jobId, onProgress, interval = 2000, timeout = 300000) {
        return new Promise((resolve, reject) => {
            const startTime = Date.now();
            
            const poll = async () => {
                try {
                    const status = await this.getJobStatus(jobId);
                    
                    if (onProgress) {
                        onProgress(status);
                    }

                    if (status.status === 'completed' || status.status === 'failed') {
                        resolve(status);
                    } else if (Date.now() - startTime > timeout) {
                        reject(new Error('Job polling timeout'));
                    } else {
                        this.pollInterval = setTimeout(poll, interval);
                    }
                } catch (error) {
                    reject(error);
                }
            };

            poll();
        });
    }

    /**
     * Stop polling
     */
    stopPolling() {
        if (this.pollInterval) {
            clearTimeout(this.pollInterval);
            this.pollInterval = null;
        }
    }

    /**
     * Download the generated video
     * @param {string} jobId - The job ID
     * @param {string} filename - Output filename
     */
    async downloadVideo(jobId, filename = 'lip_dubbing_output.mp4') {
        try {
            const response = await fetch(`${this.baseURL}/api/download/${jobId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to download video');
            }

            // Get the blob
            const blob = await response.blob();

            // Create download link
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = filename;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            window.URL.revokeObjectURL(url);

            return true;
        } catch (error) {
            console.error('Error downloading video:', error);
            throw error;
        }
    }

    /**
     * Get list of all jobs
     */
    async listJobs() {
        try {
            const response = await fetch(`${this.baseURL}/api/jobs`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to list jobs');
            }

            return await response.json();
        } catch (error) {
            console.error('Error listing jobs:', error);
            throw error;
        }
    }
}

// Export for use in HTML
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SadTalkerAPIClient;
}
