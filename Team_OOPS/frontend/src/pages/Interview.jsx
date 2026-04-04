import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import Editor from '@monaco-editor/react';
import { 
  Play, CheckCircle, XCircle, Code, User, Brain, ChevronRight, FileText, 
  Settings, HelpCircle, DatabaseZap, Shield, Video, Mic, Share2, 
  MoreHorizontal, ChevronDown, Cpu, Headphones, Zap, Pause, PlayCircle, 
  Power, Send, MessageSquare, Terminal, Activity, Lock, Globe, Bot
} from 'lucide-react';

import { useLocation, useParams, useNavigate } from 'react-router-dom';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

const Interview = () => {
    const { id: urlId } = useParams();
    const location = useLocation();
    const navigate = useNavigate();
    const initialData = location.state?.initialData;
    const interviewId = urlId || initialData?.interviewId || "elite-protocol-v2";

    // 1. STATE MANAGEMENT
    const [isStarted, setIsStarted] = useState(false);
    const [isPaused, setIsPaused] = useState(false);
    const [messages, setMessages] = useState([]);
    const [inputText, setInputText] = useState('');
    const [interimText, setInterimText] = useState('');
    const [isListening, setIsListening] = useState(false);
    const [code, setCode] = useState('// Implementation Workspace\n\nfunction solution(input) {\n    // Optimal logic here\n    return null;\n}');
    const [loading, setLoading] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [stats, setStats] = useState({ cpu: 12, mem: 45, latency: 14 });

    const scrollRef = useRef(null);
    const videoRef = useRef(null);
    const recognitionRef = useRef(null);
    const silenceTimerRef = useRef(null);
    const isSendingRef = useRef(false);
    const inputRef = useRef(''); // Real-time text mirror for timers

    useEffect(() => {
        if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }, [messages]);

    // Simulated Neural Stats
    useEffect(() => {
        const interval = setInterval(() => {
            setStats({
                cpu: Math.floor(Math.random() * 20) + 10,
                mem: Math.floor(Math.random() * 5) + 40,
                latency: Math.floor(Math.random() * 10) + 10
            });
        }, 3000);
        return () => clearInterval(interval);
    }, []);

    useEffect(() => {
        inputRef.current = inputText;
    }, [inputText]);

    // Dedicated Mic Guardian: Hard-restarts mic if it stops unexpectedly
    useEffect(() => {
        const checkMic = setInterval(() => {
            if (isStarted && !isPaused && !isSpeaking && !loading && !isListening) {
                try { 
                    if (!recognitionRef.current) return;
                    recognitionRef.current.start(); 
                } catch(e){}
            }
        }, 500); // More aggressive check
        return () => clearInterval(checkMic);
    }, [isStarted, isPaused, isSpeaking, loading, isListening]);

    // 2. STT (Speech Registration)
    useEffect(() => {
        if (('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) && !recognitionRef.current) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const recognition = new SpeechRecognition();
            recognition.continuous = true;
            recognition.interimResults = true;
            recognition.lang = 'en-US'; 

            recognition.onstart = () => setIsListening(true);
            recognition.onerror = (event) => {
                console.warn(`[MIC_PROTOCOL_ERROR]: ${event.error}`);
                setIsListening(false);
                // Restart on no-speech
                if (event.error === 'no-speech' && isStarted && !isPaused && !isSpeaking) {
                     try { recognition.start(); } catch(e){}
                }
            };
            recognition.onend = () => {
                setIsListening(false);
                if (isStarted && !isPaused && !isSpeaking && !loading) {
                    try { recognition.start(); } catch(e){}
                }
            };

            recognition.onresult = (event) => {
                if (isPaused || loading || isSendingRef.current || isSpeaking) return;
                
                let finalTranscript = '';
                let interimTranscript = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    if (event.results[i].isFinal) {
                        finalTranscript += event.results[i][0].transcript;
                    } else {
                        interimTranscript += event.results[i][0].transcript;
                    }
                }

                if (finalTranscript) {
                    const newText = (inputRef.current + ' ' + finalTranscript).trim();
                    setInputText(newText);
                    inputRef.current = newText; 
                    setInterimText(''); 
                    
                    // AUTO-TRANSMIT: 10s Timeout requested by USER
                    clearTimeout(silenceTimerRef.current);
                    silenceTimerRef.current = setTimeout(() => {
                        if (inputRef.current.trim().length >= 1) { 
                             handleSendMessage(); 
                        }
                    }, 10000); 
                } else if (interimTranscript) {
                    setInterimText(interimTranscript);
                }
            };
            recognitionRef.current = recognition;
        }
    }, [isStarted, isPaused, isSpeaking, loading]);

    // 3. VOICE (Clean Browser Sync)
    const speakAIVoice = (text) => {
        if (!text) return;
        setIsSpeaking(true);
        recognitionRef.current?.stop(); 
        window.speechSynthesis.cancel();
        
        const utt = new SpeechSynthesisUtterance(text);
        utt.rate = 1.0;
        utt.pitch = 1.0;
        
        // Safety timeout for isSpeaking
        const safetyTimeout = setTimeout(() => {
            setIsSpeaking(false);
        }, 30000); // 30s max speech

        utt.onend = () => {
            clearTimeout(safetyTimeout);
            setIsSpeaking(false);
            if (isStarted && !isPaused) {
                try { recognitionRef.current?.start(); } catch(e){}
            }
        };
        window.speechSynthesis.speak(utt);
    };

    const handleConclude = async () => {
        try {
            setLoading(true);
            const res = await fetch(`${API_URL}/interviews/conclude`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ interviewId: interviewId })
            });
            const result = await res.json();
            navigate('/results', { state: { result } });
        } catch (e) {
            console.error("Conclusion Error:", e);
        } finally {
            setLoading(false);
        }
    };

    const [submitProgress, setSubmitProgress] = useState(0);

    // 4. CORE COMMANDS
    const startLifeCycle = async () => {
        try {
            setLoading(true);
            const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
            if (videoRef.current) videoRef.current.srcObject = stream;
            
            setIsStarted(true);
            const welcomeMsg = initialData?.question || "Session initiated. I've analyzed your background and the role requirements. To begin, could you please introduce yourself and walk me through your professional journey?";
            setMessages([{ role: 'assistant', content: welcomeMsg }]);
            speakAIVoice(welcomeMsg);
        } catch (err) {
            alert("Protocol error: Mic and Webcam access are required for high-fidelity sync.");
        } finally {
            setLoading(false);
        }
    };

    // Robust Auto-submit with Progress (10s Mode)
    useEffect(() => {
        let interval;
        if (inputRef.current.trim().length > 0 && !loading && !isSpeaking && !isSendingRef.current) {
             setSubmitProgress(100);
             interval = setInterval(() => {
                 setSubmitProgress(prev => Math.max(0, prev - 1)); // 1% every 100ms = 10s
             }, 100);
        } else {
             setSubmitProgress(0);
        }
        return () => clearInterval(interval);
    }, [inputText, loading, isSpeaking]);

    const handleSendMessage = async (rawText = null) => {
        const text = (rawText || inputRef.current).trim();
        if (!text || loading || isSendingRef.current) return;
        
        isSendingRef.current = true;
        clearTimeout(silenceTimerRef.current);
        setSubmitProgress(0); // Reset
        setMessages(prev => [...prev, { role: 'user', content: text }]);
        setInputText('');
        inputRef.current = ''; 
        setLoading(true);

        try {
            const res = await fetch(`${API_URL}/interviews/reply`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ interviewId: interviewId, candidateAnswer: text })
            });
            const data = await res.json();
            
            const nextQ = data.next_question || data.question;
            if (nextQ) {
                setMessages(prev => [...prev, { role: 'assistant', content: nextQ }]);
                speakAIVoice(nextQ);
            }
        } catch (e) {
            console.error("Link interrupted");
        } finally {
            setLoading(false);
            isSendingRef.current = false;
        }
    };

    // Explicitly toggle listening if needed
    const toggleListening = () => {
        if (!recognitionRef.current) return;
        try {
            if (isListening) {
                recognitionRef.current.stop();
            } else {
                recognitionRef.current.start();
            }
        } catch(e) {
            console.error("STT Toggle Error:", e);
        }
    };

    return (
        <div className="flex flex-col h-screen bg-[#050505] text-white font-sans overflow-hidden">
            
            {/* Header / Protocol Bar */}
            <header className="h-14 bg-black border-b border-white/5 flex items-center justify-between px-6 z-50">
                <div className="flex items-center gap-4">
                    <div className="p-1.5 bg-primary/20 rounded-lg border border-primary/20">
                        <Brain size={18} className="text-primary" />
                    </div>
                    <div className="flex flex-col">
                        <span className="text-sm font-black uppercase tracking-tighter italic">Intervyo <span className="text-primary">Elite</span></span>
                        <div className="flex items-center gap-2">
                             <div className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" />
                             <span className="text-[8px] font-black font-mono text-white/30 uppercase tracking-widest">Protocol-Active :: 0x7E2</span>
                        </div>
                    </div>
                </div>

                <div className="flex items-center gap-6">
                    <div className="hidden md:flex items-center gap-4 border-l border-white/5 px-6">
                        {[
                            { label: 'Latency', val: stats.latency + 'ms', icon: Activity },
                            { label: 'Neural_Load', val: stats.cpu + '%', icon: Cpu },
                        ].map(item => (
                            <div key={item.label} className="flex items-center gap-2">
                                <item.icon size={12} className="text-white/20" />
                                <span className="text-[8px] font-black uppercase tracking-widest text-white/30">{item.label}: <span className="text-white/60">{item.val}</span></span>
                            </div>
                        ))}
                    </div>
                </div>
            </header>

            <main className="flex-1 flex overflow-hidden">
                
                {/* Left Side: Sensory Input & Neural Stats */}
                <div className="w-[320px] flex flex-col border-r border-white/5 bg-black/40">
                    <div className="p-6 space-y-6">
                        {/* Webcam Protocol */}
                        <div className="relative aspect-[4/3] bg-card rounded-2xl border border-white/5 overflow-hidden shadow-2xl group">
                            <video ref={videoRef} autoPlay playsInline muted className="w-full h-full object-cover filter contrast-125 brightness-90 grayscale-[20%]" />
                            <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
                            {!isStarted && (
                                <div className="absolute inset-0 bg-black/80 flex flex-col items-center justify-center p-6 text-center space-y-6 backdrop-blur-sm">
                                    <div className="w-12 h-12 rounded-full border-2 border-primary/20 flex items-center justify-center animate-spin border-t-primary" />
                                    <button onClick={startLifeCycle} className="w-full py-4 bg-primary text-black rounded-xl font-black text-xs uppercase tracking-[0.2em] shadow-[0_0_30px_rgba(34,197,94,0.3)] hover:scale-105 active:scale-95 transition-all">
                                        Initiate Protocol
                                    </button>
                                </div>
                            )}
                            <div className="absolute top-4 left-4 flex gap-2">
                                <span className="px-2 py-0.5 bg-red-600 text-white text-[7px] font-black rounded uppercase tracking-tighter">Live_Visual</span>
                                {isListening && <span className="px-2 py-0.5 bg-primary text-black text-[7px] font-black rounded uppercase tracking-tighter animate-pulse">Sync_Listening</span>}
                            </div>
                        </div>

                        {/* Neural Audio Visualizer (CSS purely) */}
                        <div className="h-12 flex items-end justify-center gap-1 px-4">
                            {[1,2,3,4,5,6,7,8,7,6,5,4,3,2,1].map((h, i) => (
                                <motion.div 
                                    key={i}
                                    animate={{ height: (isSpeaking || isListening) ? [8, h*4, 8] : 8 }}
                                    transition={{ duration: 0.5, repeat: Infinity, delay: i * 0.05 }}
                                    className={`w-1 rounded-full ${isSpeaking ? 'bg-primary' : (isListening ? 'bg-blue-400' : 'bg-white/10')}`}
                                />
                            ))}
                        </div>

                        {/* System Logs */}
                        <div className="space-y-4">
                            <div className="flex items-center gap-2">
                                <Terminal size={14} className="text-white/20" />
                                <span className="text-[10px] font-black uppercase tracking-[0.2em] text-white/40">Protocol Logs</span>
                            </div>
                            <div className="space-y-3 font-mono text-[9px] uppercase tracking-wider text-white/20 italic">
                                <div className="flex items-center gap-2"><div className="w-1 h-1 rounded-full bg-emerald-500" /> Environment calibrated</div>
                                <div className="flex items-center gap-2"><div className="w-1 h-1 rounded-full bg-emerald-500" /> Neural link established</div>
                                <div className="flex items-center gap-2"><div className="w-1 h-1 rounded-full bg-emerald-500" /> Voice synthesis online</div>
                                <div className="flex items-center gap-2 animate-pulse"><div className="w-1 h-1 rounded-full bg-primary" /> Analyzing sentiment...</div>
                            </div>
                        </div>
                    </div>

                    <div className="mt-auto p-6 border-t border-white/5 space-y-4">
                         <div className="flex justify-between items-center text-[8px] font-black uppercase text-white/20 tracking-widest">
                            <span>Encryption</span>
                            <span className="text-primary flex items-center gap-1"><Lock size={8}/> AES-256-GCM</span>
                         </div>
                         <div className="flex justify-between items-center text-[8px] font-black uppercase text-white/20 tracking-widest">
                            <span>Node</span>
                            <span className="text-white/40 flex items-center gap-1"><Globe size={8}/> AWS_US_EAST_1</span>
                         </div>
                         <button 
                            onClick={handleConclude}
                            disabled={loading}
                            className="w-full mt-4 py-3 bg-red-500/10 border border-red-500/30 text-red-500 rounded-xl text-[10px] font-black uppercase tracking-widest hover:bg-red-500 hover:text-white transition-all shadow-lg shadow-red-500/5 active:scale-95 disabled:opacity-30"
                         >
                             Terminate Protocol
                         </button>
                    </div>
                </div>

                {/* Center/Right: IDE & Dialogue Mesh */}
                <div className="flex-1 flex flex-col bg-black relative">
                    {/* IDE SECTION */}
                    <div className="h-[45%] relative border-b border-white/5 flex flex-col bg-[#050505]">
                        <div className="h-10 bg-white/[0.03] border-b border-white/5 flex items-center justify-between px-4">
                            <div className="flex items-center gap-6 h-full">
                                <div className="flex items-center gap-2 text-primary border-b-2 border-primary h-full px-2">
                                    <Code size={14} />
                                    <span className="text-[10px] font-black uppercase tracking-[0.2em]">Solution.js</span>
                                </div>
                                <div className="flex items-center gap-2 text-white/20 hover:text-white/40 transition-colors h-full px-2 cursor-not-allowed">
                                    <FileText size={14} />
                                    <span className="text-[10px] font-black uppercase tracking-[0.2em]">Context.md</span>
                                </div>
                            </div>
                            <div className="flex items-center gap-3">
                                <div className="flex items-center gap-2 px-2 py-1 bg-white/5 rounded border border-white/10">
                                    <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                                    <span className="text-[9px] font-black uppercase tracking-tighter text-white/40 italic">Syntax_Verified</span>
                                </div>
                                <button className="flex items-center gap-2 px-3 py-1 bg-primary/10 border border-primary/20 text-primary rounded text-[9px] font-black uppercase tracking-widest hover:bg-primary hover:text-black transition-all group">
                                    <Play size={10} className="group-hover:translate-x-0.5 transition-transform" /> Sync_Deploy
                                </button>
                            </div>
                        </div>
                        
                        <div className="flex-1 relative group overflow-hidden">
                            <div className="absolute inset-0 bg-gradient-to-tr from-primary/5 to-transparent pointer-events-none z-10" />
                            <Editor 
                                height="100%" 
                                theme="vs-dark" 
                                language="javascript" 
                                value={code} 
                                onChange={setCode} 
                                options={{ 
                                    minimap: { enabled: false }, 
                                    fontSize: 14,
                                    fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
                                    backgroundColor: '#050505',
                                    lineNumbers: 'on',
                                    scrollBeyondLastLine: false,
                                    padding: { top: 20 },
                                    cursorStyle: 'block',
                                    renderLineHighlight: 'all',
                                    activeParameterHint: true,
                                    formatOnPaste: true,
                                    wordWrap: 'on'
                                }} 
                            />
                        </div>

                        {/* IDE Status Bar */}
                        <div className="h-6 bg-black border-t border-white/5 flex items-center justify-between px-4 text-[8px] font-black uppercase tracking-widest text-white/20">
                            <div className="flex items-center gap-4 italic opacity-50">
                                <span>Encoding: UTF-8</span>
                                <span className="flex items-center gap-1"><Shield size={8}/> Secure_Link</span>
                            </div>
                            <div className="flex items-center gap-4">
                                <span>JS Runtime: 2.1.0</span>
                                <span className="text-primary/40">Status: Listening_Ready</span>
                            </div>
                        </div>
                    </div>

                    {/* CONSOLIDATED DIALOGUE MESH */}
                    <div className="h-[380px] flex flex-col bg-background relative">
                        {/* Overlay Gradient for depth */}
                        <div className="absolute inset-x-0 top-0 h-10 bg-gradient-to-b from-black to-transparent z-10 pointer-events-none" />

                        <div className="flex-1 overflow-y-auto p-8 space-y-8 custom-scrollbar">
                            <AnimatePresence>
                                {messages.length === 0 ? (
                                    <div className="h-full flex flex-col items-center justify-center space-y-4 opacity-20">
                                        <MessageSquare size={40} />
                                        <p className="text-[10px] font-black uppercase tracking-[0.4em]">Standby for signal initiation...</p>
                                    </div>
                                ) : (
                                    <div className="space-y-10">
                                        {messages.map((m, i) => (
                                            <motion.div 
                                                initial={{ opacity: 0, x: m.role === 'user' ? 20 : -20 }}
                                                animate={{ opacity: 1, x: 0 }}
                                                key={i} 
                                                className={`flex gap-6 ${m.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
                                            >
                                                <div className={`w-8 h-8 rounded-xl flex-shrink-0 flex items-center justify-center border ${m.role === 'user' ? 'bg-primary/20 border-primary/20 text-primary' : 'bg-white/5 border-white/10 text-white/40'}`}>
                                                    {m.role === 'user' ? <User size={16}/> : <Bot size={16}/>}
                                                </div>
                                                <div className={`max-w-[75%] space-y-2 ${m.role === 'user' ? 'text-right' : 'text-left'}`}>
                                                    <div className="text-[8px] font-black uppercase tracking-[0.2em] opacity-30">{m.role === 'user' ? 'Cadidate_Vector' : 'AI_Interviewer_Alpha'}</div>
                                                    <div className={`p-5 rounded-2xl border ${m.role === 'user' ? 'bg-primary/5 border-primary/20 text-white' : 'bg-card/50 border-white/5 text-emerald-50/90 shadow-xl'}`}>
                                                        <p className={`leading-relaxed ${m.role === 'assistant' ? 'text-lg font-medium font-display' : 'text-sm font-medium opacity-80'}`}>{m.content}</p>
                                                    </div>
                                                </div>
                                            </motion.div>
                                        ))}
                                        {loading && (
                                            <div className="flex items-center gap-3">
                                                <div className="w-6 h-6 rounded-lg bg-primary/10 border border-primary/20 flex items-center justify-center">
                                                    <Activity size={12} className="text-primary animate-pulse" />
                                                </div>
                                                <div className="text-[9px] text-primary/40 font-black uppercase tracking-widest animate-pulse">Neural_Processing...</div>
                                            </div>
                                        )}
                                    </div>
                                )}
                            </AnimatePresence>
                            <div ref={scrollRef} />
                        </div>

                        {/* Input Protocol */}
                        <div className="p-6 bg-black border-t border-white/5 space-y-4">
                            {submitProgress > 0 && (
                                <div className="max-w-4xl mx-auto h-0.5 bg-white/5 rounded-full overflow-hidden">
                                     <motion.div 
                                         animate={{ width: `${submitProgress}%` }}
                                         className="h-full bg-emerald-500 shadow-[0_0_10px_#10b981]"
                                     />
                                </div>
                            )}
                            <div className="max-w-4xl mx-auto flex gap-4 bg-white/5 border border-white/10 rounded-2xl p-2 focus-within:border-primary/40 transition-all shadow-inner items-center">
                                <button 
                                    onClick={toggleListening}
                                    className={`p-2.5 rounded-xl transition-all ${isListening ? 'bg-primary/20 text-primary animate-pulse' : 'bg-white/5 text-white/20 hover:bg-white/10'}`}
                                >
                                    <Mic size={20} />
                                </button>
                                <input 
                                    type="text" 
                                    value={interimText ? (inputText + ' ' + interimText).trim() : inputText} 
                                    onChange={e => setInputText(e.target.value)} onKeyPress={e => e.key === 'Enter' && handleSendMessage()}
                                    placeholder={isSpeaking ? "AI synthesis in progress..." : (isListening ? "Listening... Speak now" : "Mic paused. Click to listen...")}
                                    disabled={isSpeaking}
                                    className="flex-1 bg-transparent border-none px-4 py-2 text-sm focus:ring-0 text-white font-medium placeholder:text-white/10"
                                />
                                <button 
                                    onClick={() => handleSendMessage()} 
                                    disabled={loading || isSpeaking || !inputText.trim()} 
                                    className={`px-6 py-2 rounded-xl font-black text-[10px] uppercase tracking-widest transition-all ${(!inputText.trim() || loading || isSpeaking) ? 'bg-white/5 text-white/20' : 'bg-primary text-black hover:scale-105 active:scale-95 shadow-[0_0_20px_rgba(34,197,94,0.3)]'}`}
                                >
                                    Transmit
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </main>

            <style>{`
                .custom-scrollbar::-webkit-scrollbar { width: 4px; }
                .custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
                .custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.05); border-radius: 10px; }
                .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: rgba(34,197,94,0.2); }
            `}</style>
        </div>
    );
};

export default Interview;
