import React from 'react';
import { useLocation, Link, useNavigate } from 'react-router-dom';
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts';
import { CheckCircle, AlertTriangle, ArrowRight, Brain, Target, Compass, Award, ShieldCheck, TrendingUp } from 'lucide-react';
import { motion } from 'framer-motion';

const Results = () => {
    const location = useLocation();
    const navigate = useNavigate();
    const result = location.state?.result;
  
    if (!result) {
      return (
        <div className="flex-1 flex flex-col items-center justify-center p-8 bg-[#050505] text-white">
          <Brain className="w-16 h-16 text-primary mb-6 animate-pulse" />
          <h2 className="text-2xl font-black uppercase tracking-widest mb-6">Analytic Signal Lost</h2>
          <button onClick={() => navigate('/dashboard')} className="px-10 py-4 bg-primary text-black font-black uppercase tracking-widest text-[10px] rounded-xl hover:scale-105 transition-all">Re-initiate Portal</button>
        </div>
      );
    }
  
    const isHired = result.status === "Selected";
    const statusColor = isHired ? 'from-emerald-600/20 to-emerald-400/20 text-emerald-400 border-emerald-400/40' : 'from-rose-600/20 to-rose-400/20 text-rose-500 border-rose-500/40';
  
    const chartData = [
      { subject: 'Technical', value: result.technical_score || 0, fullMark: 100 },
      { subject: 'Communication', value: result.communication_score || 0, fullMark: 100 },
      { subject: 'Overall', value: result.overall_score || 0, fullMark: 100 },
      { subject: 'Logic', value: result.problem_solving_score || 80, fullMark: 100 },
      { subject: 'Culture', value: result.culture_fit_score || 75, fullMark: 100 },
    ];
  
    return (
      <div className="flex-1 min-h-screen bg-[#050505] text-white p-6 md:p-12 overflow-y-auto">
        <div className="max-w-7xl mx-auto space-y-12 pb-20">
          
          {/* Header Dashboard */}
          <div className="flex flex-col md:flex-row items-center justify-between gap-10">
            <div className="space-y-4 text-center md:text-left">
                <motion.div 
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="inline-flex items-center gap-2 px-3 py-1 bg-white/5 border border-white/10 rounded-full text-[10px] font-black uppercase tracking-widest text-primary italic"
                >
                    <Award size={12} /> Deployment_Finalized 0x2A
                </motion.div>
                <h1 className="text-4xl md:text-6xl font-display font-black tracking-tighter">PHASE_RESULTS</h1>
                <p className="text-white/40 max-w-md font-medium">Neural assessment complete. Your professional vector has been analyzed across 186 distinct data points.</p>
            </div>
  
            <motion.div 
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                className={`px-12 py-8 rounded-3xl bg-gradient-to-br ${statusColor} border-2 backdrop-blur-3xl flex flex-col items-center justify-center text-center shadow-2xl relative overflow-hidden`}
            >
                <div className="absolute inset-0 bg-white/5 opacity-50 bg-[url('https://www.transparenttextures.com/patterns/carbon-fibre.png')]" />
                <span className="text-[10px] font-black uppercase tracking-[0.4em] mb-4 opacity-50 relative z-10">Hiring Signal</span>
                <h2 className="text-5xl font-display font-black tracking-tighter italic relative z-10">
                    {result.status?.toUpperCase() || (isHired ? "SELECTED" : "NOT_SELECTED")}
                </h2>
                <div className="w-full h-1 bg-current opacity-20 mt-4 rounded-full relative z-10" />
            </motion.div>
          </div>
  
          {/* Main Analytics Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            
            {/* Radar View */}
            <motion.div initial={{ opacity: 0, x: -30 }} animate={{ opacity: 1, x: 0 }} className="glass-panel p-10 border-white/5 flex flex-col items-center">
                <h3 className="text-xs font-black uppercase tracking-[0.3em] text-white/30 mb-8 self-start">Neural_Pattern_Radar</h3>
                <div className="w-full aspect-square relative">
                    <ResponsiveContainer width="100%" height="100%">
                        <RadarChart cx="50%" cy="50%" outerRadius="80%" data={chartData}>
                            <PolarGrid stroke="rgba(255,255,255,0.05)" />
                            <PolarAngleAxis dataKey="subject" tick={{ fill: 'rgba(255,255,255,0.4)', fontSize: 10, fontWeight: 900 }} />
                            <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />
                            <Radar name="Candidate" dataKey="value" stroke="#22c55e" fill="#22c55e" fillOpacity={0.4} />
                        </RadarChart>
                    </ResponsiveContainer>
                </div>
                <div className="mt-10 grid grid-cols-2 gap-8 w-full p-6 bg-white/5 rounded-3xl border border-white/5 shadow-inner">
                    <div className="text-center space-y-1">
                        <div className="text-3xl font-black italic">{result.overall_score}<span className="text-primary text-lg">%</span></div>
                        <div className="text-[8px] font-black uppercase text-white/20 tracking-tighter">Hiring_Index</div>
                    </div>
                    <div className="text-center space-y-1 border-l border-white/10">
                        <div className="text-3xl font-black italic text-sky-400">{result.technical_score}<span className="text-lg text-sky-400/50">%</span></div>
                        <div className="text-[8px] font-black uppercase text-white/20 tracking-tighter">Tech_Depth</div>
                    </div>
                </div>
            </motion.div>
  
            {/* Feedback & Roadmap */}
            <motion.div initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} className="lg:col-span-2 space-y-8">
                <div className="glass-panel p-10 border-white/5">
                    <div className="flex items-center gap-3 mb-8">
                        <Compass className="text-primary" size={24} />
                        <h3 className="text-lg font-black uppercase tracking-widest italic">Executive Summary</h3>
                    </div>
                    <p className="text-emerald-50/80 leading-relaxed font-medium italic text-lg lg:text-xl border-l-[3px] border-primary/40 pl-8 ml-2">
                        "{result.feedback}"
                    </p>
                </div>
  
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    {/* Strengths */}
                    <div className="glass-panel p-8 border-emerald-500/10">
                        <div className="flex items-center gap-3 mb-6 text-emerald-400">
                            <ShieldCheck size={20} />
                            <h4 className="text-[10px] font-black uppercase tracking-[0.2em]">Dominant_Strengths</h4>
                        </div>
                        <ul className="space-y-4">
                            {result.strengths?.map((s, i) => (
                                <li key={i} className="flex gap-4 p-4 bg-emerald-500/5 rounded-2xl border border-emerald-500/10 text-sm font-medium leading-snug">
                                    <span className="text-emerald-500 font-black">#0{i+1}</span> {s}
                                </li>
                            ))}
                        </ul>
                    </div>
                    {/* Improvements */}
                    <div className="glass-panel p-8 border-rose-500/10">
                        <div className="flex items-center gap-3 mb-6 text-rose-500">
                            <TrendingUp size={20} />
                            <h4 className="text-[10px] font-black uppercase tracking-[0.2em]">Critical_Growth_Areas</h4>
                        </div>
                        <ul className="space-y-4">
                            {result.improvements?.map((s, i) => (
                                <li key={i} className="flex gap-4 p-4 bg-rose-500/5 rounded-2xl border border-rose-500/10 text-sm font-medium leading-snug">
                                    <span className="text-rose-500 font-black">#0{i+1}</span> {s}
                                </li>
                            ))}
                        </ul>
                    </div>
                </div>
  
                {/* Roadmap */}
                {(result.development_roadmap || result.roadmap) && (
                    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-panel p-10 border-primary/20 bg-primary/5 relative group overflow-hidden">
                        <div className="absolute -right-20 -top-20 p-20 opacity-5 group-hover:opacity-10 transition-opacity"><Brain size={400}/></div>
                        <div className="flex items-center gap-3 mb-8">
                            <Target className="text-primary" size={24} />
                            <h3 className="text-lg font-black uppercase tracking-widest italic">Strategic Dev Roadmap</h3>
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 relative z-10">
                            {(result.development_roadmap || result.roadmap)?.map((step, i) => (
                                <div key={i} className="flex gap-6 items-center p-6 bg-black/40 rounded-2xl border border-white/5 hover:border-primary/40 transition-all">
                                    <div className="w-12 h-12 rounded-full bg-primary/10 border border-primary/20 flex items-center justify-center text-primary font-black font-mono text-xl">{i+1}</div>
                                    <p className="flex-1 text-sm font-bold uppercase tracking-tighter opacity-80">{step}</p>
                                </div>
                            ))}
                        </div>
                    </motion.div>
                )}
            </motion.div>
          </div>
  
          {/* Final Actions */}
          <div className="flex flex-col sm:flex-row gap-6 pt-10 items-center justify-center border-t border-white/5">
                <button 
                  onClick={() => navigate('/dashboard')}
                  className="px-12 py-5 bg-primary text-black font-black uppercase tracking-widest text-xs rounded-2xl hover:scale-110 active:scale-95 transition-all shadow-[0_0_50px_rgba(34,197,94,0.3)] flex items-center gap-4"
                >
                    Return to Dashboard <ArrowRight size={18} />
                </button>
                <button 
                  onClick={() => window.print()}
                  className="px-12 py-5 border border-white/10 bg-white/5 text-white font-black uppercase tracking-widest text-xs rounded-2xl hover:bg-white/10 transition-all"
                >
                    Download Protocol Report
                </button>
          </div>
        </div>
  
        <style>{`
          .glass-panel {
            background: rgba(10, 10, 10, 0.4);
            backdrop-filter: blur(40px);
            border-radius: 2rem;
            border: 1px solid rgba(255, 255, 255, 0.05);
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
          }
        `}</style>
      </div>
    );
  };
  
export default Results;

