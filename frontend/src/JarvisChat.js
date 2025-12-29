                                                                                                                                                                                                                                                                                                                                           import React, { useState, useEffect, useRef } from 'react';
import './JarvisChat.css';

const JarvisChat = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const synthesisRef = useRef(null);

  // Initialize Web Speech API
  useEffect(() => {
    // Speech Recognition
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;
      recognitionRef.current.lang = 'en-IN';

      recognitionRef.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setInputText(transcript);
        setIsListening(false);
      };

      recognitionRef.current.onerror = (event) => {
        setIsListening(false);
        
        // Handle different error types silently or with appropriate messages
        if (event.error === 'network') {
          // Network errors are common with speech recognition - handle silently
          console.info('Voice recognition requires internet connection (this is normal)');
        } else if (event.error === 'not-allowed') {
          addMessage('assistant', '🎤 Microphone access denied. Please enable microphone permissions in your browser settings to use voice input.');
        } else if (event.error === 'no-speech') {
          // No speech detected - this is normal user behavior
          console.info('No speech detected');
        } else if (event.error === 'audio-capture') {
          addMessage('assistant', '🎤 Microphone not found. Please check your microphone connection.');
        } else if (event.error === 'aborted') {
          // User aborted - no action needed
        } else {
          // Other errors
          console.warn('Speech recognition error:', event.error);
        }
      };

      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }

    // Speech Synthesis
    if ('speechSynthesis' in window) {
      synthesisRef.current = window.speechSynthesis;
    }

    // Ensure speaking state is cleared on mount
    setIsSpeaking(false);

    // Welcome message
    setTimeout(() => {
      addMessage('assistant', 'Hello! I\'m Yoursaathi, your AI loan assistant. How can I help you today?');
    }, 500);

    // Cleanup on unmount
    return () => {
      if (synthesisRef.current) {
        synthesisRef.current.cancel();
      }
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
    };
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const addMessage = (role, text, metadata = {}) => {
    setMessages(prev => [...prev, { 
      role, 
      text, 
      timestamp: new Date().toISOString(),
      metadata 
    }]);
  };

  const handleSendMessage = async () => {
    if (!inputText.trim()) return;

    const userMessage = inputText.trim();
    addMessage('user', userMessage);
    setInputText('');
    setIsTyping(true);

    try {
      const response = await fetch('http://localhost:8000/api/yoursaathi/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: getUserId(),
          message: userMessage,
          voice_enabled: voiceEnabled
        })
      });

      const data = await response.json();
      setIsTyping(false);
      setIsSpeaking(false); // Reset speaking state

      if (data.response) {
        addMessage('assistant', data.response, data.metadata || {});
        
        // Speak response if voice is enabled
        if (voiceEnabled && data.voice) {
          speakText(data.voice.text || data.response);
        }
      }
    } catch (error) {
      console.error('Error sending message:', error);
      setIsTyping(false);
      setIsSpeaking(false); // Reset speaking state on error
      addMessage('assistant', 'I\'m having trouble connecting. Please try again in a moment.');
    }
  };

  const startListening = () => {
    if (recognitionRef.current && !isListening) {
      setIsListening(true);
      recognitionRef.current.start();
    }
  };

  const stopListening = () => {
    if (recognitionRef.current && isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    }
  };

  const speakText = (text) => {
    if (!synthesisRef.current) {
      setIsSpeaking(false);
      return;
    }

    // Stop any ongoing speech
    synthesisRef.current.cancel();
    
    // Small delay to ensure cancel completes
    setTimeout(() => {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = 'en-IN';
      utterance.rate = 1.15;  // Slightly faster, more energetic
      utterance.pitch = 1.2;  // Higher pitch, friendlier tone
      utterance.volume = 1.0;

      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => setIsSpeaking(false);
      utterance.onerror = (e) => {
        console.error('Speech synthesis error:', e);
        setIsSpeaking(false);
      };

      // Try to use an Indian English voice if available
      const voices = synthesisRef.current.getVoices();
      const indianVoice = voices.find(voice => voice.lang === 'en-IN');
      if (indianVoice) {
        utterance.voice = indianVoice;
      }

      // Force timeout to prevent stuck state (max 30 seconds)
      const maxDuration = Math.min(text.length * 100, 30000);
      const timeoutId = setTimeout(() => {
        synthesisRef.current?.cancel();
        setIsSpeaking(false);
      }, maxDuration);

      // Clear timeout when speech ends
      utterance.onend = () => {
        clearTimeout(timeoutId);
        setIsSpeaking(false);
      };

      synthesisRef.current.speak(utterance);
    }, 100);
  };

  const stopSpeaking = () => {
    if (synthesisRef.current) {
      synthesisRef.current.cancel();
    }
    setIsSpeaking(false);
  };

  const handleClose = () => {
    stopSpeaking();
    if (recognitionRef.current) {
      recognitionRef.current.stop();
    }
    setIsListening(false);
    setIsOpen(false);
  };

  const getUserId = () => {
    let userId = localStorage.getItem('yoursaathi_user_id');
    if (!userId) {
      userId = 'user_' + Math.random().toString(36).substr(2, 9);
      localStorage.setItem('yoursaathi_user_id', userId);
    }
    return userId;
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <>
      {/* Floating Chat Bubble */}
      {!isOpen && (
        <div className="jarvis-bubble" onClick={() => setIsOpen(true)}>
          <div className="jarvis-bubble-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </div>
          <div className="jarvis-pulse-ring"></div>
          <div className="jarvis-pulse-ring-2"></div>
          {isSpeaking && <div className="jarvis-speaking-indicator"></div>}
        </div>
      )}

      {/* Chat Panel */}
      {isOpen && (
        <div className="jarvis-chat-panel">
          {/* Header */}
          <div className="jarvis-header">
            <div className="jarvis-header-info">
              <div className="jarvis-avatar">
                <div className="jarvis-avatar-glow"></div>
                <span>Y</span>
              </div>
              <div className="jarvis-header-text">
                <h3>Yoursaathi</h3>
                <p className="jarvis-status">
                  {isTyping ? 'Typing...' : isSpeaking ? 'Speaking...' : 'Online'}
                </p>
              </div>
            </div>
            <div className="jarvis-header-actions">
              <button 
                className={`jarvis-voice-btn ${voiceEnabled ? 'active' : ''}`}
                onClick={() => setVoiceEnabled(!voiceEnabled)}
                title="Toggle voice"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
                </svg>
              </button>
              <button 
                className="jarvis-close-btn"
                onClick={handleClose}
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          {/* Messages */}
          <div className="jarvis-messages">
            {messages.map((msg, idx) => (
              <div key={idx} className={`jarvis-message ${msg.role}`}>
                {msg.role === 'assistant' && (
                  <div className="jarvis-message-avatar">Y</div>
                )}
                <div className="jarvis-message-content">
                  <div className="jarvis-message-text">
                    {msg.text}
                  </div>
                  {msg.metadata?.suggestions && (
                    <div className="jarvis-suggestions">
                      {msg.metadata.suggestions.map((suggestion, i) => (
                        <button
                          key={i}
                          className="jarvis-suggestion-btn"
                          onClick={() => {
                            setInputText(suggestion);
                            handleSendMessage();
                          }}
                        >
                          {suggestion}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                {msg.role === 'user' && (
                  <div className="jarvis-message-avatar user">U</div>
                )}
              </div>
            ))}
            
            {isTyping && (
              <div className="jarvis-message assistant">
                <div className="jarvis-message-avatar">Y</div>
                <div className="jarvis-message-content">
                  <div className="jarvis-typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Voice Visualization */}
          {(isListening || isSpeaking) && (
            <div className="jarvis-voice-visualizer">
              <div className="jarvis-voice-wave">
                <span style={{ animationDelay: '0s' }}></span>
                <span style={{ animationDelay: '0.1s' }}></span>
                <span style={{ animationDelay: '0.2s' }}></span>
                <span style={{ animationDelay: '0.3s' }}></span>
                <span style={{ animationDelay: '0.4s' }}></span>
              </div>
              <p>{isListening ? 'Listening...' : 'Speaking...'}</p>
            </div>
          )}

          {/* Input */}
          <div className="jarvis-input-container">
            <textarea
              className="jarvis-input"
              placeholder="Type your message..."
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyPress={handleKeyPress}
              rows={1}
            />
            <div className="jarvis-input-actions">
              {voiceEnabled && (
                <button
                  className={`jarvis-mic-btn ${isListening ? 'listening' : ''}`}
                  onClick={isListening ? stopListening : startListening}
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
                  </svg>
                </button>
              )}
              <button
                className="jarvis-send-btn"
                onClick={handleSendMessage}
                disabled={!inputText.trim()}
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default JarvisChat;
