const API_BASE_URL = 'http://localhost:8000/api';

export async function uploadVideo(blob, sessionId) {
    const formData = new FormData();
    formData.append('file', blob, `${sessionId}.mp4`);

    try {
        const response = await fetch(`${API_BASE_URL}/upload-video`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Upload error:', error);
        throw error;
    }
}

export async function getResults(sessionId) {
    try {
        const response = await fetch(`${API_BASE_URL}/results/${sessionId}`);
        if (!response.ok) {
            throw new Error('Failed to fetch results');
        }
        return await response.json();
    } catch (error) {
        console.error('Results fetch error:', error);
        throw error;
    }
}