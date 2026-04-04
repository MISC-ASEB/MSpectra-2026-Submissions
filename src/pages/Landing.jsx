import React from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Bot, Mic, Code2, LineChart, Shield, Zap, Sparkles, Star, ChevronRight, Play, CheckCircle2, ArrowRight, BrainCircuit } from 'lucide-react';

const Landing = () => {
    const fadeIn = {
        initial: { opacity: 0, y: 20 },
        whileInView: { opacity: 1, y: 0 },
        viewport: { once: true },
        transition: { duration: 0.6 }
    };

    return (
        <div className="flex flex-col w-full bg-background overflow-x-hidden selection:bg-primary/20">
            {/* HERO SECTION */}
            <section className="relative min-h-[90vh] flex flex-col items-center justify-center pt-20 px-6 overflow-hidden">
                {/* Background Decor */}
                <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-full pointer-events-none overflow-hidden z-0">
                    <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary/20 blur-[120px] rounded-full animate-pulse-slow"></div>
                    <div className="absolute bottom-[10%] right-[-10%] w-[40%] h-[40%] bg-blue-500/10 blur-[120px] rounded-full"></div>
                </div>

                <div className="z-10 max-w-6xl w-full text-center space-y-10">
                    <motion.div 
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full border border-primary/20 bg-primary/5 text-primary text-[10px] font-black uppercase tracking-[0.2em] mb-4"
                    >
                        <Sparkles size={12} className="text-primary" />
                        Next-Gen Interview Intelligence
                    </motion.div>
                    
                    <motion.h1 
                        initial={{ opacity: 0, y: 30 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, ease: "easeOut" }}
                        className="text-6xl md:text-8xl font-display font-black tracking-tight leading-[0.9] text-white"
                    >
                        CRACK THE <br />
                        <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary via-emerald-400 to-indigo-500">
                            ELITE INTERVIEW
                        </span>
                    </motion.h1>

                    <motion.p 
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2, duration: 0.8 }}
                        className="text-lg md:text-xl text-white/60 max-w-2xl mx-auto font-medium"
                    >
                        The world's most advanced AI interview coach. Practice real-time coding, voice-native behavioral rounds, and deep system design deep-dives.
                    </motion.p>
                    
                    <motion.div 
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.4, duration: 0.8 }}
                        className="flex flex-col sm:flex-row items-center justify-center gap-6 pt-10"
                    >
                        <Link to="/auth" className="group relative px-10 py-5 bg-primary text-black font-black uppercase tracking-widest text-xs rounded-2xl overflow-hidden hover:scale-105 active:scale-95 transition-all shadow-[0_0_40px_rgba(34,197,94,0.3)]">
                            <span className="relative z-10 flex items-center gap-3">
                                Start Interview Now <ArrowRight size={16} />
                            </span>
                            <div className="absolute inset-0 bg-white/20 translate-y-full group-hover:translate-y-0 transition-transform duration-300" />
                        </Link>
                        <a href="#demo" className="px-10 py-5 border border-white/10 hover:border-white/20 bg-white/5 text-white font-black uppercase tracking-widest text-xs rounded-2xl hover:bg-white/10 transition-all flex items-center gap-3">
                            <Play size={14} fill="white" /> Watch Experience
                        </a>
                    </motion.div>

                    {/* HERO MOCKUP */}
                    <motion.div 
                        initial={{ opacity: 0, y: 100 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.6, duration: 1 }}
                        className="relative mt-20 max-w-5xl mx-auto rounded-3xl border border-white/10 bg-black/40 overflow-hidden shadow-2xl backdrop-blur-3xl group"
                    >
                        <div className="h-12 bg-white/5 border-b border-white/5 flex items-center px-6 justify-between">
                            <div className="flex gap-2">
                                <div className="w-3 h-3 rounded-full bg-red-500/50" />
                                <div className="w-3 h-3 rounded-full bg-yellow-500/50" />
                                <div className="w-3 h-3 rounded-full bg-emerald-500/50" />
                            </div>
                            <div className="text-[10px] font-mono text-white/20 uppercase tracking-widest">Protocol_Live_Session</div>
                        </div>
                        <div className="aspect-video relative overflow-hidden bg-gradient-to-br from-card to-black p-0.5">
                            <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1550751827-4bd374c3f58b?q=80&w=2070&auto=format&fit=crop')] bg-cover opacity-20 filter grayscale hover:grayscale-0 transition-all duration-700 scale-105 group-hover:scale-100" />
                            <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-transparent" />
                            
                            <div className="absolute bottom-10 left-10 text-left">
                                <div className="p-4 rounded-xl bg-black/80 border border-white/10 backdrop-blur-xl space-y-2 max-w-md">
                                    <div className="flex items-center gap-2 mb-2">
                                        <div className="w-2 h-2 rounded-full bg-primary animate-pulse" />
                                        <span className="text-[10px] font-black uppercase text-primary">AI Interviewer</span>
                                    </div>
                                    <p className="text-white font-display font-medium leading-relaxed italic">"Interesting approach. How would you optimize the time complexity of this solution for N &gt; 1,000,000?"</p>
                                </div>
                            </div>
                        </div>
                    </motion.div>
                </div>
            </section>

            {/* FEATURES BENTO GRID */}
            <section id="features" className="py-32 px-6 max-w-7xl mx-auto w-full">
                <div className="text-center mb-20 space-y-4">
                    <h2 className="text-4xl md:text-5xl font-display font-black text-white px-2">BUILT FOR ELITE TALENT</h2>
                    <p className="text-white/40 max-w-xl mx-auto uppercase tracking-widest text-[10px] font-bold">The definitive tech stack for interview preparation</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    {/* Big Item 1 */}
                    <motion.div {...fadeIn} className="md:col-span-2 glass-panel p-10 hover:border-primary/40 transition-all group overflow-hidden relative">
                        <div className="relative z-10 space-y-6">
                            <div className="w-14 h-14 rounded-2xl bg-primary/10 border border-primary/20 flex items-center justify-center text-primary group-hover:scale-110 transition-transform">
                                <Mic size={28} />
                            </div>
                            <h3 className="text-3xl font-display font-bold">Voice-Native Realism</h3>
                            <p className="text-white/50 text-lg">Speak naturally. Our AI detects tone, confidence, and filler words just like a human panelist. No more "typing-only" practice.</p>
                            <div className="flex flex-wrap gap-3">
                                {['Zero Latency', 'Nuance Detection', 'Multi-Accent Support'].map(t => (
                                    <span key={t} className="px-3 py-1 bg-white/5 rounded-full text-[10px] font-black uppercase text-white/30 border border-white/5">{t}</span>
                                ))}
                            </div>
                        </div>
                        <div className="absolute -right-20 -bottom-20 w-80 h-80 bg-primary/5 blur-[100px] rounded-full group-hover:bg-primary/10 transition-colors" />
                    </motion.div>

                    {/* Small Item 1 */}
                    <motion.div {...fadeIn} className="glass-panel p-10 hover:border-indigo-400/40 transition-all flex flex-col justify-between group">
                        <div className="w-14 h-14 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400">
                            <Code2 size={28} />
                        </div>
                        <div>
                            <h3 className="text-2xl font-display font-bold mb-4">Embedded IDE</h3>
                            <p className="text-white/50 text-sm">Write, run, and optimize code in real-time. Supports JS, Python, Go, and more.</p>
                        </div>
                    </motion.div>

                    {/* Small Item 2 */}
                    <motion.div {...fadeIn} className="glass-panel p-10 hover:border-emerald-400/40 transition-all flex flex-col justify-between group">
                        <div className="w-14 h-14 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
                            <LineChart size={28} />
                        </div>
                        <div>
                            <h3 className="text-2xl font-display font-bold mb-4">Deep Analytics</h3>
                            <p className="text-white/50 text-sm">Radar charts on your technical depth, logic, and behavioral scores after every session.</p>
                        </div>
                    </motion.div>

                    {/* Big Item 2 */}
                    <motion.div {...fadeIn} className="md:col-span-2 glass-panel p-10 hover:border-primary/40 transition-all group overflow-hidden relative">
                        <div className="relative z-10 space-y-6">
                            <div className="w-14 h-14 rounded-2xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
                                <Bot size={28} />
                            </div>
                            <h3 className="text-3xl font-display font-bold">Multi-Agent Panel</h3>
                            <p className="text-white/50 text-lg">Interview with different personas: The Skeptical Architect, The Friendly HR, or The Aggressive Tech Lead.</p>
                            <div className="flex flex-wrap gap-3">
                                {['Adaptive Persona', 'Chain-of-Thought AI', 'Resume Contextualization'].map(t => (
                                    <span key={t} className="px-3 py-1 bg-white/5 rounded-full text-[10px] font-black uppercase text-white/30 border border-white/5">{t}</span>
                                ))}
                            </div>
                        </div>
                    </motion.div>
                </div>
            </section>

            {/* HOW IT WORKS */}
            <section className="py-32 bg-white/5 relative overflow-hidden">
                <div className="max-w-7xl mx-auto px-6 grid grid-cols-1 lg:grid-cols-2 gap-20 items-center">
                    <div>
                        <div className="text-[10px] font-black text-primary uppercase tracking-[0.3em] mb-6">Execution Protocol</div>
                        <h2 className="text-5xl font-display font-black text-white mb-10 leading-tight">PREPARE LIKE A <br />PROFESSIONAL</h2>
                        
                        <div className="space-y-8">
                            {[
                                { title: "Protocol Initiation", desc: "Upload your resume and the job description to calibrate the AI agents." },
                                { title: "Live Simulation", desc: "Engage in a 45-minute live interview covering all dimensions of the role." },
                                { title: "Feedback Loop", desc: "Receive a comprehensive report with a hiring confidence score and improvement paths." }
                            ].map((step, i) => (
                                <div key={i} className="flex gap-6">
                                    <div className="flex-shrink-0 w-12 h-12 rounded-full border border-white/10 flex items-center justify-center text-xl font-black font-mono bg-black text-primary">{i+1}</div>
                                    <div>
                                        <h4 className="text-white font-bold mb-2 uppercase tracking-wide">{step.title}</h4>
                                        <p className="text-white/40 text-sm max-w-sm">{step.desc}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                    <div className="relative">
                        <div className="aspect-square rounded-3xl border border-white/5 bg-black p-8 flex items-center justify-center relative group">
                            <div className="absolute inset-0 grayscale opacity-40 hover:opacity-100 hover:grayscale-0 transition-all duration-700 bg-[url('https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?q=80&w=2070&auto=format&fit=crop')] bg-cover rounded-3xl" />
                            <div className="relative z-10 w-full aspect-video glass-panel border-primary/20 bg-primary/5 flex flex-col items-center justify-center gap-4 text-primary p-4 text-center">
                                <Zap className="animate-pulse" size={48} />
                                <span className="font-mono text-[10px] font-black uppercase tracking-[0.4em]">Engine_Hot_Standby</span>
                                <div className="h-1 w-full bg-white/5 rounded-full overflow-hidden max-w-[200px]">
                                    <motion.div 
                                        initial={{ width: 0 }}
                                        whileInView={{ width: '80%' }}
                                        transition={{ duration: 2, repeat: Infinity }}
                                        className="h-full bg-primary" 
                                    />
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* TRUSTED BY / SOCIAL PROOF */}
            <section className="py-20 border-y border-white/5 flex flex-col items-center justify-center gap-10">
                <p className="text-[10px] font-black uppercase text-white/30 tracking-[0.4em]">Used by engineers from global giants</p>
                <div className="flex flex-wrap items-center justify-center gap-16 opacity-30 grayscale contrast-125">
                    {['GOOGL', 'META', 'AMZN', 'NFLX', 'TSLA'].map(l => (
                        <span key={l} className="text-3xl font-display font-black tracking-tighter text-white">{l}</span>
                    ))}
                </div>
            </section>

            {/* FINAL CTA */}
            <section className="py-32 px-6 flex flex-col items-center text-center">
                <div className="p-20 rounded-3xl border border-primary/20 bg-primary/5 relative overflow-hidden group max-w-5xl w-full">
                    <div className="absolute top-0 right-0 p-10 opacity-10 group-hover:opacity-20 transition-opacity">
                        <BrainCircuit size={300} />
                    </div>
                    <div className="relative z-10 space-y-10">
                        <h2 className="text-5xl md:text-7xl font-display font-black text-white">READY TO <br />ASCEND?</h2>
                        <p className="text-white/60 text-lg max-w-xl mx-auto">Join 10,000+ candidates who have cracked tech giants using INTERVYO AI.</p>
                        <Link to="/auth" className="px-12 py-6 bg-primary text-black font-black uppercase tracking-widest text-sm rounded-2xl hover:scale-110 active:scale-95 transition-all shadow-2xl inline-block">
                            Start Free Protocol
                        </Link>
                    </div>
                </div>
            </section>

            {/* FOOTER */}
            <footer className="py-20 border-t border-white/5 px-6">
                <div className="max-w-7xl mx-auto grid grid-cols-2 lg:grid-cols-5 gap-12 lg:gap-20">
                    <div className="col-span-2 space-y-6">
                         <div className="flex items-center gap-3">
                            <Bot className="text-primary w-8 h-8" />
                            <span className="font-black text-2xl tracking-tighter text-white">INTERVYO<span className="text-primary font-light italic">AI</span></span>
                        </div>
                        <p className="text-white/40 text-sm max-w-[300px]">The next evolution in interview intelligence. Built with Neural Labs technology for specialized technical assessments.</p>
                    </div>
                    {[
                        { title: "Platform", links: ["Practice", "Roadmaps", "Company Deep-dives"] },
                        { title: "Company", links: ["About", "Engineers", "Contact"] },
                        { title: "Legal", links: ["Privacy", "Terms", "Waitlist"] }
                    ].map((col, i) => (
                        <div key={i} className="space-y-6">
                            <h5 className="text-[10px] font-black uppercase text-white tracking-[0.2em]">{col.title}</h5>
                            <ul className="space-y-4">
                                {col.links.map(l => (
                                    <li key={l}><a href="#" className="text-white/40 hover:text-primary transition-all text-sm font-medium">{l}</a></li>
                                ))}
                            </ul>
                        </div>
                    ))}
                </div>
                <div className="max-w-7xl mx-auto pt-20 mt-20 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-6">
                    <p className="text-white/20 text-[10px] font-bold uppercase tracking-widest">&copy; 2026 NEURAL LABS INC. ALL PROTOCOLS RESERVED.</p>
                    <div className="flex gap-6 opacity-40">
                         <Star size={16} fill="white" />
                         <Zap size={16} fill="white" />
                         <Shield size={16} fill="white" />
                    </div>
                </div>
            </footer>
        </div>
    );
};

export default Landing;
