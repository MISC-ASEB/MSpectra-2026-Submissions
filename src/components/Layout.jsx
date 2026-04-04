import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { BrainCircuit, Menu, User, LogOut, ChevronDown, Bell, Zap, X, LayoutDashboard, Settings, HelpCircle } from 'lucide-react';
import { auth } from '../firebaseConfig';
import { onAuthStateChanged, signOut } from "firebase/auth";
import { motion, AnimatePresence } from 'framer-motion';

const Layout = ({ children }) => {
    const navigate = useNavigate();
    const location = useLocation();
    const [user, setUser] = useState(null);
    const [dropdownOpen, setDropdownOpen] = useState(false);
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

    useEffect(() => {
        const unsub = onAuthStateChanged(auth, (u) => {
            setUser(u);
        });
        return () => unsub();
    }, []);

    const handleLogout = async () => {
        await signOut(auth);
        setDropdownOpen(false);
        navigate('/auth');
    };

    const isActive = (path) => location.pathname === path;

    return (
        <div className="min-h-screen bg-background text-white flex flex-col font-sans selection:bg-primary/20">
            
            {/* Premium Glassmorphic Header */}
            <nav className="w-full h-20 border-b border-white/5 bg-black/60 backdrop-blur-xl flex items-center justify-between px-6 md:px-10 sticky top-0 z-[100]">
                <Link to="/" className="flex items-center gap-3 group relative">
                    <div className="p-2 bg-gradient-to-tr from-primary/20 to-emerald-500/10 rounded-xl border border-white/10 group-hover:border-primary/50 transition-all shadow-lg shadow-primary/5">
                        <BrainCircuit className="text-primary w-6 h-6 group-hover:rotate-[15deg] transition-transform duration-500" />
                    </div>
                    <div className="flex flex-col">
                        <span className="font-display font-black text-2xl tracking-tighter leading-none text-white">INTERVYO<span className="text-primary italic font-light">AI</span></span>
                        <span className="text-[7px] uppercase tracking-[0.4em] font-black font-mono text-white/30 mt-1">Neural Intelligence Protocol</span>
                    </div>
                </Link>

                {/* Desktop Navigation */}
                <div className="hidden lg:flex items-center gap-10">
                    <div className="flex items-center gap-8 text-[10px] font-black uppercase tracking-widest text-white/40">
                        <Link to="/" className={`hover:text-primary transition-colors ${isActive('/') ? 'text-primary' : ''}`}>System_Home</Link>
                        <Link to="/dashboard" className={`hover:text-primary transition-colors ${isActive('/dashboard') ? 'text-primary' : ''}`}>Platform_Hub</Link>
                        <a href="#features" className="hover:text-primary transition-colors">Core_Modules</a>
                    </div>

                    <div className="h-6 w-[1px] bg-white/10" />

                    {user ? (
                        <div className="relative">
                            <button 
                                onClick={() => setDropdownOpen(!dropdownOpen)}
                                className="flex items-center gap-3 p-1.5 pl-4 pr-1.5 bg-white/5 border border-white/10 rounded-2xl hover:bg-white/10 transition-all active:scale-95 group"
                            >
                                <div className="flex flex-col items-end">
                                    <span className="text-[10px] font-black text-white/90 truncate max-w-[120px]">{user.displayName || user.email?.split('@')[0]}</span>
                                    <span className="text-[7px] text-primary/60 font-bold uppercase tracking-tighter">Verified_ID</span>
                                </div>
                                <div className="w-8 h-8 rounded-xl border border-white/10 overflow-hidden shadow-inner group-hover:border-primary/50 transition-all relative">
                                    {user.photoURL ? (
                                        <img src={user.photoURL} alt="p" className="w-full h-full object-cover" />
                                    ) : (
                                        <div className="w-full h-full bg-primary/10 flex items-center justify-center text-primary font-bold text-xs">
                                            {user.email?.[0].toUpperCase()}
                                        </div>
                                    )}
                                </div>
                                <ChevronDown size={14} className={`text-white/30 transition-transform duration-300 ${dropdownOpen ? 'rotate-180' : ''}`} />
                            </button>

                            <AnimatePresence>
                                {dropdownOpen && (
                                    <motion.div 
                                        initial={{ y: 10, opacity: 0, scale: 0.95 }} 
                                        animate={{ y: 0, opacity: 1, scale: 1 }} 
                                        exit={{ y: 10, opacity: 0, scale: 0.95 }} 
                                        className="absolute right-0 mt-4 w-60 bg-card/95 backdrop-blur-2xl border border-white/10 p-2 z-[200] shadow-2xl rounded-2xl overflow-hidden"
                                    >
                                        <div className="absolute inset-0 bg-primary/5 opacity-50 blur-2xl" />
                                        <div className="relative space-y-1">
                                            {[
                                                { icon: LayoutDashboard, label: "Platform Hub", path: "/dashboard" },
                                                { icon: User, label: "Neural Identity", path: "/profile" },
                                                { icon: HelpCircle, label: "Support Node", path: "/help" }
                                            ].map(item => (
                                                <Link key={item.label} to={item.path} onClick={() => setDropdownOpen(false)} className="flex items-center gap-3 p-3 hover:bg-white/5 rounded-xl transition-all group">
                                                    <item.icon size={16} className="text-white/40 group-hover:text-primary" />
                                                    <span className="text-[10px] font-black uppercase tracking-widest text-white/60 group-hover:text-white">{item.label}</span>
                                                </Link>
                                            ))}
                                            
                                            <button 
                                                onClick={handleLogout}
                                                className="w-full flex items-center gap-3 p-3 hover:bg-red-500/10 text-red-500/80 rounded-xl transition-all group mt-2 border-t border-white/5"
                                            >
                                                <LogOut size={16} className="group-hover:translate-x-1 transition-transform" />
                                                <span className="text-[10px] font-black uppercase tracking-widest">Terminate Link</span>
                                            </button>
                                        </div>
                                    </motion.div>
                                )}
                            </AnimatePresence>
                        </div>
                    ) : (
                        <Link 
                            to="/auth" 
                            className="px-8 py-3 bg-primary text-black font-black text-[10px] rounded-xl hover:shadow-[0_0_30px_rgba(34,197,94,0.3)] hover:scale-105 transition-all active:scale-95 uppercase tracking-[0.2em]"
                        >
                            Initiate_Session
                        </Link>
                    )}
                </div>

                {/* Mobile Menu Button */}
                <button 
                    onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                    className="lg:hidden p-2 text-white/60 hover:text-white transition-colors"
                >
                    {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
                </button>
            </nav>

            {/* Mobile Navigation Mesh */}
            <AnimatePresence>
                {mobileMenuOpen && (
                    <motion.div 
                        initial={{ opacity: 0, x: '100%' }}
                        animate={{ opacity: 1, x: 0 }}
                        exit={{ opacity: 0, x: '100%' }}
                        className="fixed inset-0 z-[150] bg-background/95 backdrop-blur-2xl lg:hidden flex flex-col p-10 pt-24"
                    >
                        <div className="flex flex-col gap-8">
                             <Link to="/" onClick={() => setMobileMenuOpen(false)} className="text-4xl font-display font-black text-white hover:text-primary transition-colors">HOME</Link>
                             <Link to="/dashboard" onClick={() => setMobileMenuOpen(false)} className="text-4xl font-display font-black text-white hover:text-primary transition-colors">PLATFORM</Link>
                             <Link to="/auth" onClick={() => setMobileMenuOpen(false)} className="text-4xl font-display font-black text-primary transition-colors underline underline-offset-8">LOGIN</Link>
                        </div>
                        <div className="mt-auto border-t border-white/10 pt-10">
                            <p className="text-[10px] font-black text-white/30 tracking-[0.4em] uppercase mb-4">Neural Labs Intelligence</p>
                            <div className="flex gap-4">
                                <Zap className="text-primary" size={20} />
                                <BrainCircuit className="text-white/40" size={20} />
                            </div>
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Main Content Area */}
            <main className="flex-1 w-full flex flex-col relative z-10">
                {children}
            </main>

            {/* Micro-Interaction Bar */}
            <div className="fixed bottom-0 left-0 w-full h-[1px] bg-gradient-to-r from-transparent via-primary/20 to-transparent z-[100] opacity-50" />
        </div>
    );
};

export default Layout;
