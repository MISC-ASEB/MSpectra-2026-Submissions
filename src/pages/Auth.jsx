import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { auth, googleProvider } from '../firebaseConfig';
import { signInWithPopup, signInWithEmailAndPassword, createUserWithEmailAndPassword } from "firebase/auth";
import { Smartphone, Globe, ShieldCheck, Quote, Info, Mail, LogIn, Terminal } from 'lucide-react';

const Auth = () => {
    const navigate = useNavigate();
    const [step, setStep] = useState(1);
    const [loading, setLoading] = useState(false);
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [captcha, setCaptcha] = useState('');
    const [error, setError] = useState('');
    const [showWelcome, setShowWelcome] = useState(true);

    const quotes = [
        "The coding interview is more than just a test; it's a conversation about how you think.",
        "Your potential is only limited by your preparation. Let's get started."
    ];
    const [currentQuote] = useState(quotes[Math.floor(Math.random() * quotes.length)]);

    useEffect(() => {
        const timer = setTimeout(() => setShowWelcome(false), 3000);
        return () => clearTimeout(timer);
    }, []);

    const handleEmailAuth = async (e) => {
        e.preventDefault();
        if (captcha.toUpperCase() !== '7X9P') {
            setError('Invalid Captcha. Please enter 7X9P');
            return;
        }
        setLoading(true);
        setError('');

        try {
            // Attempt Login
            await signInWithEmailAndPassword(auth, email, password);
            navigate('/dashboard');
        } catch (err) {
            if (err.code === 'auth/user-not-found' || err.code === 'auth/invalid-credential') {
                try {
                    // or Auto-Signup if they aren't found
                    await createUserWithEmailAndPassword(auth, email, password);
                    navigate('/dashboard');
                } catch (signUpErr) {
                    setError(`Auth Error: ${signUpErr.message}`);
                }
            } else {
                setError(`Auth Error: ${err.message}`);
            }
        } finally {
            setLoading(false);
        }
    };

    const handleGoogleLogin = async () => {
        setLoading(true);
        setError('');
        try {
            await signInWithPopup(auth, googleProvider);
            navigate('/dashboard');
        } catch (err) {
            console.error("Firebase OAuth Error:", err);
            if (err.code === 'auth/unauthorized-domain') {
                 setError(
                    <div className="flex flex-col gap-3">
                        <p>Firebase Domain Error: Vercel is not authorized yet.</p>
                        <button 
                            onClick={() => navigate('/dashboard')}
                            className="bg-primary text-black px-4 py-2 rounded-lg font-black uppercase text-[10px] hover:scale-105 transition-transform"
                        >
                            🚀 Skip Login & Continue as Guest
                        </button>
                    </div>
                 );
            } else {
                setError(`Firebase Google Login Error: ${err.message}. Make sure 'Google' is Enabled in your Firebase Sign-in methods.`);
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex-1 flex items-center justify-center p-4 relative bg-[#050505]">
            <AnimatePresence>
                {showWelcome && (
                    <motion.div 
                        initial={{ y: 0 }}
                        exit={{ y: '-100%' }}
                        transition={{ duration: 1, ease: [0.77, 0, 0.175, 1] }}
                        className="fixed inset-0 z-[100] bg-primary flex flex-col items-center justify-center overflow-hidden"
                    >
                        <motion.h1 
                           initial={{ opacity: 0, scale: 0.8 }}
                           animate={{ opacity: 1, scale: 1 }}
                           className="text-white text-5xl md:text-7xl font-black tracking-tighter"
                        >
                           welcome to <span className="text-black">intervyo ai</span>.
                        </motion.h1>
                        <motion.div 
                          initial={{ width: 0 }}
                          animate={{ width: '100px' }}
                          className="h-1 bg-white mt-4"
                        />
                    </motion.div>
                )}
            </AnimatePresence>

            <div className="flex flex-col md:flex-row w-full max-w-5xl gap-12 items-center">
                
                <div className="hidden md:flex flex-col flex-1 space-y-8">
                    <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} className="space-y-4">
                        <Quote className="text-primary w-12 h-12 opacity-50" />
                        <h3 className="text-3xl font-bold leading-tight text-white">{currentQuote}</h3>
                        <p className="text-gray-500 italic">— AI Interview Coach</p>
                    </motion.div>
                    
                    <div className="grid grid-cols-2 gap-4">
                        <div className="p-4 glass-panel border-white/5 space-y-2 text-white">
                            <ShieldCheck className="text-green-500 w-5 h-5" />
                            <p className="text-xs font-bold font-mono tracking-widest uppercase">G_AUTH_ENABLED</p>
                            <p className="text-[10px] text-gray-500">Firebase-driven Secure Authentication.</p>
                        </div>
                        <div className="p-4 glass-panel border-white/5 space-y-2 text-white">
                            <Mail className="text-blue-500 w-5 h-5" />
                            <p className="text-xs font-bold font-mono tracking-widest uppercase">EMAIL_PRIMARY</p>
                            <p className="text-[10px] text-gray-500">Fast sign-in via personal account.</p>
                        </div>
                    </div>

                    <button 
                      onClick={() => navigate('/dashboard')} 
                      className="w-full py-3 bg-yellow-500/10 hover:bg-yellow-500/20 text-yellow-500 border border-yellow-500/30 rounded-lg text-[10px] font-black tracking-widest uppercase flex items-center justify-center gap-2"
                    >
                        <Terminal size={12} /> Use Developer Direct Access
                    </button>
                </div>

                <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="w-full max-w-md glass-panel p-8 relative overflow-hidden">
                    <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-primary to-transparent opacity-50"></div>
                    
                    <h2 className="text-3xl font-black mb-2 text-center tracking-tighter text-white uppercase italic">
                        Access Portal
                    </h2>

                    <button 
                         onClick={() => navigate('/dashboard')}
                         className="w-full py-4 mb-6 bg-primary text-black hover:bg-white transition-all flex items-center justify-center gap-3 font-black rounded-xl active:scale-95 shadow-xl shadow-primary/20 border-2 border-black animate-pulse"
                    >
                         🚀 GUEST START: NO LOGIN REQUIRED
                    </button>

                    {error && <div className="bg-red-500/10 border border-red-500/40 text-red-500 p-3 rounded-lg text-xs mb-6 text-center font-bold tracking-tight">{error}</div>}

                    <div className="space-y-6">
                        {/* Direct Google Access */}
                        <button 
                            onClick={handleGoogleLogin}
                            disabled={loading}
                            className="w-full py-4 bg-white text-black hover:bg-gray-100 transition-all flex items-center justify-center gap-3 font-black rounded-xl active:scale-95 shadow-xl shadow-white/5"
                        >
                            <Globe size={18} className="text-primary" />
                            Log In with Gmail Account
                        </button>

                        <div className="relative">
                            <div className="absolute inset-0 flex items-center"><span className="w-full border-t border-white/5"></span></div>
                            <div className="relative flex justify-center text-[9px] uppercase tracking-widest font-black"><span className="bg-[#0f0f13] px-4 text-gray-700">Alternative Entry</span></div>
                        </div>

                        <form onSubmit={handleEmailAuth} className="space-y-4">
                            <div>
                                <div className="flex bg-black/40 border border-white/10 rounded-xl overflow-hidden focus-within:border-primary transition-all">
                                    <span className="p-4 bg-white/5 text-gray-400 text-sm border-r border-white/5 flex items-center px-5"><Mail size={16}/></span>
                                    <input 
                                        type="email" 
                                        required 
                                        value={email}
                                        onChange={e => setEmail(e.target.value)}
                                        className="w-full bg-transparent p-4 text-white outline-none font-bold" 
                                        placeholder="email@example.com" 
                                    />
                                </div>
                            </div>
                            <div>
                                <div className="flex bg-black/40 border border-white/10 rounded-xl overflow-hidden focus-within:border-primary transition-all">
                                    <span className="p-4 bg-white/5 text-gray-400 text-sm border-r border-white/5 flex items-center px-5"><ShieldCheck size={16}/></span>
                                    <input 
                                        type="password" 
                                        required 
                                        value={password}
                                        onChange={e => setPassword(e.target.value)}
                                        className="w-full bg-transparent p-4 text-white outline-none font-bold" 
                                        placeholder="········" 
                                    />
                                </div>
                            </div>
                            
                            <div>
                                <div className="flex gap-2">
                                     <div className="flex-1 bg-stripes bg-primary/10 rounded-xl p-3 flex items-center justify-center font-mono font-black italic tracking-widest text-primary select-none line-through decoration-2 text-xl drop-shadow-md">
                                        7X9P
                                     </div>
                                     <input 
                                        type="text" 
                                        value={captcha}
                                        onChange={e => setCaptcha(e.target.value)}
                                        className="w-24 bg-black/40 border border-white/10 rounded-xl p-3 text-white focus:border-primary outline-none uppercase text-center font-black" 
                                        placeholder="Captcha" 
                                        required
                                     />
                                </div>
                            </div>

                            <button disabled={loading} type="submit" className="w-full glass-panel border border-primary/30 text-primary hover:bg-primary hover:text-black font-black py-4 rounded-xl mt-2 disabled:opacity-50 transition-all active:scale-95 flex items-center justify-center gap-2">
                                <LogIn size={18} />
                                {loading ? 'ACCESSING...' : 'SIGN IN / SIGN UP'}
                            </button>
                        </form>
                    </div>
                </motion.div>
            </div>
        </div>
    );
};

export default Auth;
