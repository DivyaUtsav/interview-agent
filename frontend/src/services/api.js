import axios from 'axios';

const API_BASE = 'http://localhost:8000';

export const checkHealth = async () => {
    try {
        const res = await axios.get(`${API_BASE}/health`);
        return res.data.status === 'ok';
    } catch (error) {
        console.error("Health check failed:", error);
        return false;
    }
};

export const sendMessage = async (message) => {
    try {
        const res = await axios.post(`${API_BASE}/interview/chat`, { message });
        // Return full response object (includes reply and audio_url)
        return res.data;
    } catch (error) {
        console.error("Chat error:", error);
        // Return format matching backend response
        return { reply: "Sorry, I couldn't connect to the server.", audio_url: null };
    }
};

export const sendAudio = async (audioBlob) => {
    const formData = new FormData();
    formData.append('file', audioBlob, 'recording.wav');

    try {
        const res = await axios.post(`${API_BASE}/interview/voice`, formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
        return res.data;
    } catch (error) {
        console.error("Voice error:", error);
        return { reply: "Error processing audio.", audio_url: null };
    }
};
