import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { UploadCloud, FileText, Settings, Play } from 'lucide-react';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

const Dashboard = () => {
  const navigate = useNavigate();
  const [file, setFile] = useState(null);
  const [jobDesc, setJobDesc] = useState('');
  const [mode, setMode] = useState('practice');
  const [loading, setLoading] = useState(false);

  const handleStart = async (e) => {
    e.preventDefault();
    if (!file || !jobDesc) return alert("Please provide resume and job description.");
    setLoading(true);

    const formData = new FormData();
    formData.append('resume', file);
    formData.append('candidateName', 'Candidate'); 
    formData.append('jobDescription', jobDesc);
    formData.append('mode', mode);

    try {
      const res = await fetch(`${API_BASE}/interviews/start`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if(data.interviewId) {
        navigate(`/interview/${data.interviewId}`, { state: { initialData: data }});
      } else {
        alert("Failed: " + JSON.stringify(data));
      }
    } catch(err) {
      console.error(err);
      alert("Error submitting to backend");
    }
    setLoading(false);
  };

  return (
    <div className="flex-1 p-8 max-w-6xl mx-auto w-full">
      <div className="mb-8">
        <h1 className="text-3xl font-bold">Session Setup</h1>
        <p className="text-gray-400">Configure your upcoming interview session</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* Left Column */}
        <div className="space-y-6">
          <div className="glass-panel p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2"><FileText className="text-primary"/> 1. Upload Resume</h2>
            <div className="border-2 border-dashed border-white/20 rounded-xl p-8 flex flex-col items-center justify-center bg-black/20 hover:bg-black/30 transition cursor-pointer"
                 onClick={() => document.getElementById('resume-upload').click()}>
              <UploadCloud className="w-12 h-12 text-gray-400 mb-3" />
              <p className="text-gray-300 font-medium">{file ? file.name : "Click to upload PDF/TXT"}</p>
              <input id="resume-upload" type="file" className="hidden" accept=".pdf,.txt" onChange={(e) => setFile(e.target.files[0])} />
            </div>
          </div>

          <div className="glass-panel p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2"><Settings className="text-primary"/> 3. Interview Mode</h2>
            <div className="flex gap-4">
              <button onClick={() => setMode('practice')} className={`flex-1 py-3 rounded-lg border ${mode === 'practice' ? 'border-primary bg-primary/20 text-white' : 'border-white/10 text-gray-400'} transition`}>Practice Mode</button>
              <button onClick={() => setMode('real')} className={`flex-1 py-3 rounded-lg border ${mode === 'real' ? 'border-red-500 bg-red-500/20 text-white' : 'border-white/10 text-gray-400'} transition`}>Real Mode</button>
            </div>
          </div>
        </div>

        {/* Right Column */}
        <div className="space-y-6">
          <div className="glass-panel p-6 h-full flex flex-col">
            <h2 className="text-xl font-semibold mb-4">2. Target Job Description</h2>
            <textarea 
              className="flex-1 w-full bg-black/40 border border-white/10 rounded-xl p-4 text-white focus:border-primary outline-none resize-none min-h-[250px]"
              placeholder="Paste the job description or required skills here..."
              value={jobDesc}
              onChange={(e) => setJobDesc(e.target.value)}
            ></textarea>
            
            <button 
              onClick={handleStart}
              disabled={loading}
              className="mt-6 w-full py-4 bg-primary hover:bg-blue-600 text-white font-bold rounded-xl flex justify-center items-center gap-2 transition-transform active:scale-95 disabled:opacity-50"
            >
              {loading ? (
                <>Initializing Brain...</>
              ) : (
                <><Play fill="currentColor" size={20}/> Start Assessment</>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
