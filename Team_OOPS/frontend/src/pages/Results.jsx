import React from 'react';
import { useLocation, Link, useNavigate } from 'react-router-dom';
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts';
import { CheckCircle, AlertTriangle, ArrowRight } from 'lucide-react';
import { motion } from 'framer-motion';

const Results = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const result = location.state?.result;

  if (!result) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-8">
        <h2 className="text-2xl font-bold mb-4">No results found</h2>
        <button onClick={() => navigate('/dashboard')} className="px-6 py-2 bg-primary rounded">Go to Dashboard</button>
      </div>
    );
  }

  const chartData = [
    { subject: 'Technical', value: result.technical_score || 0, fullMark: 100 },
    { subject: 'Communication', value: result.communication_score || 0, fullMark: 100 },
    { subject: 'Overall', value: result.overall_score || 0, fullMark: 100 },
    { subject: 'Problem Solving', value: (result.technical_score + result.overall_score) / 2 || 0, fullMark: 100 },
    { subject: 'Confidence', value: 85, fullMark: 100 },
  ];

   const isHired = result.status === "Selected";
   const statusColor = isHired ? 'text-emerald-400' : 'text-rose-500';

   return (
     <div className="flex-1 p-8 max-w-6xl mx-auto w-full">
       <div className="mb-8 text-center mt-4">
         <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} className="inline-block p-4 rounded-full bg-black/40 border border-white/10 mb-4">
            {isHired ? <CheckCircle className="w-16 h-16 text-emerald-400" /> : <AlertTriangle className="w-16 h-16 text-rose-500" />}
         </motion.div>
         <h1 className="text-4xl font-bold mb-2">Technical Assessment Result</h1>
         <p className={`text-2xl font-black uppercase tracking-[0.2em] ${statusColor}`}>
           {result.status || (isHired ? "SELECTED" : "NOT SELECTED")}
         </p>
       </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        
        {/* Metric Chart */}
        <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} className="glass-panel p-6 flex flex-col md:col-span-1 border-primary/20">
          <h2 className="text-xl font-bold mb-6 text-center">Performance Radar</h2>
          <div className="flex-1 w-full min-h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart cx="50%" cy="50%" outerRadius="70%" data={chartData}>
                <PolarGrid stroke="rgba(255,255,255,0.1)" />
                <PolarAngleAxis dataKey="subject" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />
                <Radar name="Score" dataKey="value" stroke="#818cf8" fill="#6366f1" fillOpacity={0.4} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
          <div className="flex justify-center items-end mt-4 gap-4 text-center">
             <div>
                <div className="text-3xl font-bold text-primary">{result.overall_score}%</div>
                <div className="text-xs text-gray-500 uppercase tracking-wider">Hiring Index</div>
             </div>
          </div>
        </motion.div>

        {/* Detailed Feedback */}
        <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="glass-panel p-6 flex flex-col gap-6 md:col-span-2">
           <div>
             <h3 className="text-xl font-bold mb-2">Executive Summary</h3>
             <p className="text-gray-300 leading-relaxed bg-white/5 p-4 rounded-lg border border-white/5">
                {result.feedback}
             </p>
           </div>
           
           <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="bg-green-500/10 border border-green-500/20 p-4 rounded-lg">
                 <h4 className="font-bold text-green-400 mb-3 flex items-center gap-2">Key Strengths</h4>
                 <ul className="space-y-2">
                   {result.strengths?.map((s, i) => (
                     <li key={i} className="text-sm text-gray-300 flex items-start gap-2">
                       <span className="text-green-500 mt-0.5">•</span> {s}
                     </li>
                   ))}
                 </ul>
              </div>
              <div className="bg-red-500/10 border border-red-500/20 p-4 rounded-lg">
                 <h4 className="font-bold text-red-400 mb-3 flex items-center gap-2">Areas to Improve</h4>
                 <ul className="space-y-2">
                   {result.improvements?.map((s, i) => (
                     <li key={i} className="text-sm text-gray-300 flex items-start gap-2">
                       <span className="text-red-500 mt-0.5">•</span> {s}
                     </li>
                   ))}
                 </ul>
              </div>
           </div>

           <div className="mt-auto pt-4 flex justify-end">
              <Link to="/dashboard" className="px-6 py-3 bg-white text-black font-bold rounded-lg hover:bg-gray-200 transition flex items-center gap-2">
                New Session <ArrowRight size={18}/>
              </Link>
           </div>
        </motion.div>

      </div>
    </div>
  );
};

export default Results;
