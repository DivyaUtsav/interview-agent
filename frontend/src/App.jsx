import React, { useState, useEffect } from 'react';
import ChatInterface from './components/ChatInterface';
import AudioRecorder from './components/AudioRecorder';
import { sendMessage, sendAudio, checkHealth } from './services/api';

function App() {
    const [messages, setMessages] = useState([
        { role: 'assistant', content: "Hello! I'm your AI Interviewer. I'm ready to help you practice. What role are you interviewing for?" }
    ]);
    const [isProcessing, setIsProcessing] = useState(false);
    const [isConnected, setIsConnected] = useState(true);

    useEffect(() => {
        checkHealth().then(setIsConnected);
    }, []);

    const handleTextSubmit = async (e) => {
        e.preventDefault();
        const text = e.target.message.value;
        if (!text.trim()) return;

        // Add user message
        setMessages(prev => [...prev, { role: 'user', content: text }]);
        e.target.message.value = '';
        setIsProcessing(true);

        // Get AI response
        const response = await sendMessage(text);
        setMessages(prev => [...prev, { role: 'assistant', content: response.reply || response }]);

        // Play audio if available
        if (response.audio_url) {
            const audio = new Audio(`http://localhost:8000${response.audio_url}`);
            audio.play().catch(e => console.error("Audio playback failed:", e));
        }

        setIsProcessing(false);
    };

    const handleAudioStop = async (audioBlob) => {
        setIsProcessing(true);
        // Optimistic update? Maybe wait for transcription.

        const response = await sendAudio(audioBlob);

        if (response.user_text) {
            setMessages(prev => [...prev, { role: 'user', content: response.user_text }]);
        }

        if (response.reply) {
            setMessages(prev => [...prev, { role: 'assistant', content: response.reply }]);

            // Play audio
            if (response.audio_url) {
                const audio = new Audio(`http://localhost:8000${response.audio_url}`);
                audio.play().catch(e => console.error("Audio playback failed:", e));
            }
        }

        setIsProcessing(false);
    };

    return (
        <div className="min-h-screen bg-gray-100 p-4 md:p-8 font-sans">
            <div className="max-w-4xl mx-auto bg-white rounded-2xl shadow-xl overflow-hidden">
                {/* Header */}
                <div className="bg-indigo-900 p-6 text-white flex justify-between items-center">
                    <div>
                        <h1 className="text-2xl font-bold">Interview Agent</h1>
                        <p className="text-indigo-200 text-sm">Practice your answers with AI</p>
                    </div>
                    <div className={`px-3 py-1 rounded-full text-xs font-semibold ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}>
                        {isConnected ? 'Online' : 'Offline'}
                    </div>
                </div>

                {/* Main Content */}
                <div className="flex flex-col h-[600px]">
                    <ChatInterface messages={messages} isTyping={isProcessing} />

                    {/* Controls */}
                    <div className="p-4 bg-white border-t border-gray-100">
                        <div className="flex flex-col items-center space-y-4">
                            <AudioRecorder onRecordingComplete={handleAudioStop} isProcessing={isProcessing} />

                            <div className="w-full flex items-center space-x-2">
                                <div className="h-px bg-gray-300 flex-1"></div>
                                <span className="text-gray-400 text-sm">or type</span>
                                <div className="h-px bg-gray-300 flex-1"></div>
                            </div>

                            <form onSubmit={handleTextSubmit} className="w-full flex space-x-2">
                                <input
                                    name="message"
                                    type="text"
                                    placeholder="Type your answer..."
                                    disabled={isProcessing}
                                    className="flex-1 p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:bg-gray-50"
                                />
                                <button
                                    type="submit"
                                    disabled={isProcessing}
                                    className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
                                >
                                    Send
                                </button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default App;
