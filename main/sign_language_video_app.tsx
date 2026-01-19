import React, { useState, useRef, useEffect } from 'react';
import { Video, Mic, MicOff, VideoOff, Phone, Settings, MessageSquare, User } from 'lucide-react';

const SignLanguageVideoApp = () => {
  const [isInCall, setIsInCall] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [isVideoOff, setIsVideoOff] = useState(false);
  const [recognizedText, setRecognizedText] = useState('');
  const [currentLetter, setCurrentLetter] = useState('');
  const [sentence, setSentence] = useState('');
  const [roomId, setRoomId] = useState('');
  const [userName, setUserName] = useState('');
  const [isSignLanguageMode, setIsSignLanguageMode] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const [suggestions, setSuggestions] = useState([]);
  
  const localVideoRef = useRef(null);
  const remoteVideoRef = useRef(null);
  const canvasRef = useRef(null);
  const mediaStreamRef = useRef(null);

  // Simulated sign language recognition (in production, this would call your Python backend)
  const simulateSignRecognition = () => {
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    const randomLetter = letters[Math.floor(Math.random() * letters.length)];
    setCurrentLetter(randomLetter);
    
    // Simulate adding to sentence
    if (Math.random() > 0.7) {
      setSentence(prev => prev + randomLetter);
      
      // Simulate suggestions
      const words = ['HELLO', 'WORLD', 'THANKS', 'GOOD'];
      setSuggestions(words.slice(0, 3));
    }
  };

  // Initialize local video stream
  const initializeMedia = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 },
        audio: true
      });
      
      if (localVideoRef.current) {
        localVideoRef.current.srcObject = stream;
      }
      mediaStreamRef.current = stream;
      return stream;
    } catch (error) {
      console.error('Error accessing media devices:', error);
      alert('Please allow camera and microphone access');
    }
  };

  // Start a call
  const startCall = async () => {
    if (!roomId || !userName) {
      alert('Please enter both Room ID and Your Name');
      return;
    }
    
    await initializeMedia();
    setIsInCall(true);
    setConnectionStatus('connected');
    
    // In production, establish WebRTC connection here
    // For demo, simulate remote video
    if (remoteVideoRef.current && !isSignLanguageMode) {
      // Simulate remote stream
      const remoteStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
      remoteVideoRef.current.srcObject = remoteStream;
    }

    // Start sign language recognition if enabled
    if (isSignLanguageMode) {
      const interval = setInterval(simulateSignRecognition, 1000);
      return () => clearInterval(interval);
    }
  };

  // End call
  const endCall = () => {
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop());
    }
    if (remoteVideoRef.current && remoteVideoRef.current.srcObject) {
      remoteVideoRef.current.srcObject.getTracks().forEach(track => track.stop());
    }
    setIsInCall(false);
    setConnectionStatus('disconnected');
    setSentence('');
    setCurrentLetter('');
  };

  // Toggle audio
  const toggleAudio = () => {
    if (mediaStreamRef.current) {
      const audioTrack = mediaStreamRef.current.getAudioTracks()[0];
      if (audioTrack) {
        audioTrack.enabled = !audioTrack.enabled;
        setIsMuted(!audioTrack.enabled);
      }
    }
  };

  // Toggle video
  const toggleVideo = () => {
    if (mediaStreamRef.current) {
      const videoTrack = mediaStreamRef.current.getVideoTracks()[0];
      if (videoTrack) {
        videoTrack.enabled = !videoTrack.enabled;
        setIsVideoOff(!videoTrack.enabled);
      }
    }
  };

  // Speak text
  const speakText = (text) => {
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 0.9;
      window.speechSynthesis.speak(utterance);
    }
  };

  // Clear sentence
  const clearSentence = () => {
    setSentence('');
    setSuggestions([]);
  };

  // Apply suggestion
  const applySuggestion = (word) => {
    const words = sentence.split(' ');
    words[words.length - 1] = word;
    setSentence(words.join(' ') + ' ');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="bg-white/10 backdrop-blur-md rounded-t-2xl p-6 border-b border-white/20">
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <Video className="w-8 h-8" />
            Sign Language Video Communication
          </h1>
          <p className="text-white/70 mt-2">Connect and communicate across language barriers</p>
        </div>

        {!isInCall ? (
          /* Landing/Setup Screen */
          <div className="bg-white/10 backdrop-blur-md rounded-b-2xl p-8">
            <div className="max-w-md mx-auto space-y-6">
              <div>
                <label className="block text-white font-semibold mb-2">Your Name</label>
                <input
                  type="text"
                  value={userName}
                  onChange={(e) => setUserName(e.target.value)}
                  placeholder="Enter your name"
                  className="w-full px-4 py-3 rounded-lg bg-white/20 border border-white/30 text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-blue-400"
                />
              </div>

              <div>
                <label className="block text-white font-semibold mb-2">Room ID</label>
                <input
                  type="text"
                  value={roomId}
                  onChange={(e) => setRoomId(e.target.value)}
                  placeholder="Enter or create a room ID"
                  className="w-full px-4 py-3 rounded-lg bg-white/20 border border-white/30 text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-blue-400"
                />
              </div>

              <div className="flex items-center gap-3 p-4 bg-white/10 rounded-lg border border-white/20">
                <input
                  type="checkbox"
                  id="signLanguage"
                  checked={isSignLanguageMode}
                  onChange={(e) => setIsSignLanguageMode(e.target.checked)}
                  className="w-5 h-5 rounded"
                />
                <label htmlFor="signLanguage" className="text-white font-medium">
                  Enable Sign Language Recognition
                </label>
              </div>

              <button
                onClick={startCall}
                className="w-full bg-gradient-to-r from-blue-500 to-purple-500 text-white py-4 rounded-lg font-bold text-lg hover:from-blue-600 hover:to-purple-600 transition-all transform hover:scale-105 flex items-center justify-center gap-2"
              >
                <Video className="w-6 h-6" />
                Join Call
              </button>

              <div className="mt-8 p-4 bg-blue-500/20 rounded-lg border border-blue-400/30">
                <h3 className="text-white font-semibold mb-2">How it works:</h3>
                <ul className="text-white/80 text-sm space-y-1">
                  <li>• Enable sign language mode if you want to use sign recognition</li>
                  <li>• Share the Room ID with others to join the same call</li>
                  <li>• Sign language will be converted to text in real-time</li>
                  <li>• Others can respond using voice or text</li>
                </ul>
              </div>
            </div>
          </div>
        ) : (
          /* In-Call Screen */
          <div className="bg-white/10 backdrop-blur-md rounded-b-2xl p-6 space-y-4">
            {/* Status Bar */}
            <div className="flex items-center justify-between p-3 bg-white/10 rounded-lg">
              <div className="flex items-center gap-2">
                <div className={`w-3 h-3 rounded-full ${connectionStatus === 'connected' ? 'bg-green-400' : 'bg-red-400'}`}></div>
                <span className="text-white font-medium">
                  {connectionStatus === 'connected' ? 'Connected' : 'Connecting...'}
                </span>
              </div>
              <div className="text-white/70">
                Room: <span className="font-mono font-bold text-white">{roomId}</span>
              </div>
            </div>

            {/* Video Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* Local Video */}
              <div className="relative bg-black rounded-lg overflow-hidden aspect-video">
                <video
                  ref={localVideoRef}
                  autoPlay
                  muted
                  playsInline
                  className="w-full h-full object-cover"
                />
                <div className="absolute bottom-4 left-4 bg-black/60 px-3 py-1 rounded-full">
                  <span className="text-white text-sm font-medium">{userName} (You)</span>
                </div>
                {isVideoOff && (
                  <div className="absolute inset-0 bg-gray-900 flex items-center justify-center">
                    <User className="w-24 h-24 text-white/50" />
                  </div>
                )}
              </div>

              {/* Remote Video or Sign Language Recognition */}
              <div className="relative bg-black rounded-lg overflow-hidden aspect-video">
                {isSignLanguageMode ? (
                  <div className="w-full h-full bg-gradient-to-br from-purple-900 to-blue-900 flex flex-col items-center justify-center p-6">
                    <div className="text-center space-y-4">
                      <div className="text-white/60 text-sm font-medium">CURRENT SIGN</div>
                      <div className="text-8xl font-bold text-white">{currentLetter || '-'}</div>
                      <div className="text-white/60 text-sm">Recognition Active</div>
                    </div>
                  </div>
                ) : (
                  <>
                    <video
                      ref={remoteVideoRef}
                      autoPlay
                      playsInline
                      className="w-full h-full object-cover"
                    />
                    <div className="absolute bottom-4 left-4 bg-black/60 px-3 py-1 rounded-full">
                      <span className="text-white text-sm font-medium">Remote User</span>
                    </div>
                  </>
                )}
              </div>
            </div>

            {/* Sign Language Output Panel */}
            {isSignLanguageMode && (
              <div className="bg-white/10 rounded-lg p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="text-white font-semibold flex items-center gap-2">
                    <MessageSquare className="w-5 h-5" />
                    Recognized Text
                  </h3>
                  <div className="flex gap-2">
                    <button
                      onClick={() => speakText(sentence)}
                      className="px-3 py-1 bg-blue-500 text-white rounded-lg text-sm hover:bg-blue-600 transition"
                    >
                      Speak
                    </button>
                    <button
                      onClick={clearSentence}
                      className="px-3 py-1 bg-red-500 text-white rounded-lg text-sm hover:bg-red-600 transition"
                    >
                      Clear
                    </button>
                  </div>
                </div>
                
                <div className="bg-white/20 rounded-lg p-4 min-h-24 text-white text-lg font-mono">
                  {sentence || 'Start signing to see text appear here...'}
                </div>

                {suggestions.length > 0 && (
                  <div className="space-y-2">
                    <div className="text-white/70 text-sm">Suggestions:</div>
                    <div className="flex gap-2">
                      {suggestions.map((word, idx) => (
                        <button
                          key={idx}
                          onClick={() => applySuggestion(word)}
                          className="px-4 py-2 bg-purple-500/50 text-white rounded-lg hover:bg-purple-500 transition"
                        >
                          {word}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Control Bar */}
            <div className="flex items-center justify-center gap-4 p-4 bg-white/10 rounded-lg">
              <button
                onClick={toggleAudio}
                className={`p-4 rounded-full transition ${
                  isMuted ? 'bg-red-500 hover:bg-red-600' : 'bg-white/20 hover:bg-white/30'
                }`}
              >
                {isMuted ? <MicOff className="w-6 h-6 text-white" /> : <Mic className="w-6 h-6 text-white" />}
              </button>

              <button
                onClick={toggleVideo}
                className={`p-4 rounded-full transition ${
                  isVideoOff ? 'bg-red-500 hover:bg-red-600' : 'bg-white/20 hover:bg-white/30'
                }`}
              >
                {isVideoOff ? <VideoOff className="w-6 h-6 text-white" /> : <Video className="w-6 h-6 text-white" />}
              </button>

              <button
                onClick={endCall}
                className="p-4 rounded-full bg-red-500 hover:bg-red-600 transition"
              >
                <Phone className="w-6 h-6 text-white transform rotate-135" />
              </button>
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="mt-4 text-center text-white/60 text-sm">
          <p>Note: This is a demo interface. In production, integrate with your Python sign language recognition backend via WebSocket/API.</p>
        </div>
      </div>
    </div>
  );
};

export default SignLanguageVideoApp;