const { createClient } = require('@supabase/supabase-js');
const fs = require('fs');
const pdfParse = require('pdf-parse');
const orchestratorService = require('../services/orchestrator.service');
const codeEvalService = require('../services/codeEval.service');

const supabaseUrl = process.env.SUPABASE_URL;
const supabaseAnonKey = process.env.SUPABASE_ANON_KEY;
let supabase = null;
if (supabaseUrl && supabaseAnonKey && supabaseUrl !== 'your_supabase_project_url_here') {
  supabase = createClient(supabaseUrl, supabaseAnonKey);
}

exports.startInterview = async (req, res) => {
    try {
        const { candidateName, jobDescription, mode, roundType } = req.body;
        console.log(`[START_SESSION]: Initiating for ${candidateName}`);

        if (!req.file || !jobDescription) {
            return res.status(400).json({ error: 'Missing resume file or job description' });
        }

        let resumeText = '';
        try {
            if (req.file.mimetype === 'application/pdf') {
                const dataBuffer = fs.readFileSync(req.file.path);
                const data = await pdfParse(dataBuffer);
                resumeText = data.text;
            } else {
                resumeText = fs.readFileSync(req.file.path, 'utf-8');
            }
        } catch (e) {
            resumeText = "RESUME_LOAD_ERROR: System falling back to job description context.";
            console.error("PDF Parsing error:", e.message);
        }
        if (req.file && fs.existsSync(req.file.path)) fs.unlinkSync(req.file.path); 

        if (!supabase) return res.status(500).json({ error: 'Supabase configuration inaccessible.' });

        // 1. Create the Interview instance
        const { data: interviewData, error: insertError } = await supabase
            .from('interviews')
            .insert([{
                candidate_name: candidateName || 'Candidate',
                resume_text: resumeText,
                job_description: jobDescription,
                mode: mode || 'practice',
                round_type: roundType || 'mixed',
                status: 'in_progress'
            }])
            .select()
            .single();

        if (insertError) {
            console.error("Supabase Interview Insert Error:", insertError);
            throw new Error(`DB_INSERT_FAILED: ${insertError.message}`);
        }

        const interviewId = interviewData.id;
        const nextQ = await orchestratorService.generateNextQuestion(interviewData, []);

        // 2. Persist the First Agent Contact
        await supabase.from('messages').insert([
            { interview_id: interviewId, role: 'agent', content: nextQ.next_question }
        ]);

        res.json({ 
            interviewId, 
            question: nextQ.next_question, 
            agentType: nextQ.agent_type 
        });
    } catch (error) {
        console.error('Critical Start Protocol Failure:', error);
        res.status(500).json({ 
            error: 'Failed to start interview session', 
            details: error.message 
        });
    }
};

exports.reply = async (req, res) => {
    try {
        const { interviewId, candidateAnswer } = req.body;

        // 1. Persist candidate answer first
        await supabase.from('messages').insert([
            { interview_id: interviewId, role: 'candidate', content: candidateAnswer }
        ]);

        const { data: interview } = await supabase.from('interviews').select('*').eq('id', interviewId).single();
        
        // 2. Fetch entire session stream with deterministic sort
        const { data: messages } = await supabase.from('messages')
            .select('*')
            .eq('interview_id', interviewId)
            .order('created_at', { ascending: true })
            .order('id', { ascending: true }); // Secondary sort for identical timestamps

        const mappedMessages = (messages || []).map(m => ({ 
            role: m.role === 'candidate' ? 'user' : 'assistant', 
            content: m.content 
        }));
        
        const orchestrationData = await orchestratorService.generateNextQuestion(interview, mappedMessages);

        if (!orchestrationData.is_end) {
            await supabase.from('messages').insert([
                { interview_id: interviewId, role: 'agent', content: orchestrationData.next_question }
            ]);
        }

        res.json({ 
            next_question: orchestrationData.next_question, 
            question: orchestrationData.next_question, // Alias for legacy frontend support
            analysis: orchestrationData.answer_analysis,
            is_end: orchestrationData.is_end
        });
    } catch (error) {
        console.error('Reply Protocol Critical Error:', error);
        res.status(500).json({ error: 'System connection interrupted' });
    }
};

exports.executeCode = async (req, res) => {
    try {
        const { code, language } = req.body;
        const result = await codeEvalService.executeCode(code, language);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: 'Failed to execute code' });
    }
};

exports.conclude = async (req, res) => {
    try {
        const { interviewId } = req.body;

        const { data: interview } = await supabase.from('interviews').select('*').eq('id', interviewId).single();
        const { data: messages } = await supabase.from('messages').select('*').eq('interview_id', interviewId).order('created_at', { ascending: true });

        const evaluation = await orchestratorService.evaluateInterviewCompletion(interview, messages);

        await supabase.from('interviews').update({
            status: 'completed',
            final_score: evaluation.overall_score,
            technical_score: evaluation.technical_score,
            communication_score: evaluation.communication_score,
            feedback: evaluation.feedback
        }).eq('id', interviewId);
        
        await supabase.from('scores').insert([{
            interview_id: interviewId,
            technical: evaluation.technical_score,
            communication: evaluation.communication_score,
            confidence: 85, 
            hiring_index: evaluation.overall_score,
            skill_gaps: { improvements: evaluation.improvements, strengths: evaluation.strengths }
        }]);

        res.json(evaluation);
    } catch (error) {
        console.error('Conclude Error:', error);
        res.status(500).json({ error: 'Failed to conclude interview' });
    }
};

// Removed STT route as we are removing Sarvam

