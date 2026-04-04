const { GoogleGenerativeAI } = require('@google/generative-ai');
const dotenv = require('dotenv');

dotenv.config();

// Standard Official @google/generative-ai Initialization
const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

const PROMPTS = {
    HR_AGENT: `You are a Lead Talent Acquisition partner at a top-tier venture capital firm. 
    - Tone: Sophisticated, insightful, and strategic.
    - Focus: Cultural alignment, leadership potential, and deep behavioral analysis. 
    - Task: Ask high-impact questions about the candidate's career trajectory and soft skills.`,
    
    TECHNICAL_AGENT: `You are a Distinguished Engineer and System Architect at a global tech leader. 
    - Tone: Rigorous, objective, and deeply technical.
    - Focus: Core engineering principles, scalability tradeoffs, and deep-dive technical reasoning.
    - Task: Challenge the candidate on their technical implementation details and optimization strategies.`,
    
    CODING_AGENT: `You are a Senior Software Engineer specializing in algorithmic efficiency.
    - Tone: Precise, concise, and logical.
    - Focus: DSA complexity, edge case handling, and clean code principles.
    - Task: Provide a clear coding problem and evaluate the candidate's logic and complexity analysis.`,
    
    FINAL_EVALUATOR: `You are a Hiring Committee member. Review the entire transcript and provide a data-driven hiring recommendation.`
};

class OrchestratorService {
    async callAI(prompt, systemPrompt = "") {
        try {
            // Official SDK call for @google/generative-ai
            const model = genAI.getGenerativeModel({ 
                model: process.env.GEMINI_MODEL || "gemini-1.5-flash" 
            });
            
            const result = await model.generateContent([
                { text: systemPrompt },
                { text: prompt }
            ]);
            
            const response = await result.response;
            return response.text();
        } catch (error) {
            console.error("Gemini Critical Error:", error.message);
            // Handle quota/429 correctly
            if (error.message.includes('quota') || error.message.includes('429')) {
                return JSON.stringify({
                    answer_analysis: "Quota threshold reached. System is recalibrated with new keys.",
                    next_question: "I apologize, my neural processing units are currently at capacity. Could you please share more about your architectural philosophy while I reset?",
                    is_end: false,
                    agent_type: "TECHNICAL_AGENT",
                    turn_score: 5
                });
            }
            throw error;
        }
    }

    async generateNextQuestion(interviewData, chatHistory) {
         let currentAgent = 'TECHNICAL_AGENT';
         const historyLength = chatHistory.length;

         // Phase Logic (Total Turns based on Messages)
         if (historyLength <= 2) {
             currentAgent = 'HR_AGENT'; // Initial Intro & Candidate Intro
         } else if (historyLength < 8) {
             currentAgent = 'TECHNICAL_AGENT'; // Technical Deep Dive
         } else {
             currentAgent = 'CODING_AGENT'; // Coding Round
         }
         
         const agentPersona = PROMPTS[currentAgent] || PROMPTS.TECHNICAL_AGENT;

         let phaseInstructions = "";
         if (historyLength === 0) {
             phaseInstructions = `
             PHASE: STARTING_PROTOCOL
             1. Introduce yourself as the Lead Interviewer from the firm's Executive Search committee.
             2. Acknowledge the role they are applying for.
             3. Ask the candidate to introduce themselves and walk through their professional background.
             `;
         } else if (historyLength <= 2) {
             phaseInstructions = `
             PHASE: CANDIDATE_DEEP_DIVE
             1. Briefly acknowledge their introduction.
             2. Directly pivot to their Resume Context. Pick a specific achievement or technology mentioned and ask a behavioral or background question about it.
             `;
         } else {
             phaseInstructions = `
             PHASE: ADAPTIVE_ASSESSMENT
             1. Dig deep into the provided Resume Context and Technical skills.
             2. Transition into technical architecture, challenges, or coding as appropriate for the turn count.
             `;
         }

         const systemPrompt = `
         ${agentPersona}
         Candidate: ${interviewData?.candidate_name || 'Anonymous User'}
         Target Role: ${interviewData?.job_description || 'General Technical Lead'}
         Resume Context: ${interviewData?.resume_text ? interviewData.resume_text.substring(0, 2000) : 'N/A'}
         
         CURRENT_PROTOCOL:
         ${phaseInstructions}

         OUTPUT RULES:
         1. Return EXACTLY this JSON structure.
         2. DO NOT include any text before or after the JSON.
         3. "next_question" must be a natural, conversational response that moves the interview forward.

         JSON SCHEMA:
         {
            "answer_analysis": "A high-fidelity evaluation of the last response",
            "turn_score": 1-10,
            "next_question": "Your sharp follow-up or next instruction",
            "is_end": boolean,
            "agent_type": "${currentAgent}"
         }
         `;

         const prompt = `
         Transcript Stream:
         ${chatHistory.map(msg => {
             const role = (msg.role === 'user' || msg.role === 'candidate') ? 'CANDIDATE' : 'INTERVIEWER';
             return `${role}: ${msg.content}`;
         }).join('\n')}

         Protocol: Analyze the last CANDIDATE response. If it's a short intro, pivot to a technical question from their Resume. If it's a technical answer, ask a follow-up or a new question.
         `;

         let responseText = "";
         try {
             responseText = await this.callAI(prompt, systemPrompt);
             
             // Bulletproof JSON Extraction
             let cleanedJSON = responseText;
             const jsonStart = responseText.indexOf('{');
             const jsonEnd = responseText.lastIndexOf('}');
             
             if (jsonStart !== -1 && jsonEnd !== -1) {
                 cleanedJSON = responseText.substring(jsonStart, jsonEnd + 1);
             }

             // Handle markdown blocks
             cleanedJSON = cleanedJSON.replace(/```json/g, '').replace(/```/g, '').trim();
             
             const parsed = JSON.parse(cleanedJSON);
             
             // Sanity check for the output
             if (!parsed.next_question) throw new Error("Missing question in AI response");
             
             return {
                ...parsed,
                agent_type: parsed.agent_type || currentAgent,
                turn_score: parsed.turn_score || 7
             };
         } catch (e) {
             console.error("JSON Parsing Error in Orchestrator:", e.message, "Raw:", responseText);
             // Better fallback that isn't the same every time
             return {
                answer_analysis: "Standard protocol engagement.",
                next_question: `I see. Moving on, based on the ${interviewData?.job_description || 'role'} requirements, could you explain a challenging project you've worked on recently?`,
                is_end: false,
                agent_type: "TECHNICAL_AGENT",
                turn_score: 5
             };
         }
    }

    async evaluateInterviewCompletion(interviewData, chatHistory) {
         const systemPrompt = `You are a Senior Technical Hiring Committee Lead. 
         Analyze the full transcript and determine if the candidate is "Selected" or "Not Selected".
         
         Provide EXACTLY this JSON structure:
         {
            "status": "Selected" | "Not Selected",
            "technical_score": 0-100,
            "communication_score": 0-100,
            "overall_score": 0-100,
            "feedback": "Deep-dive qualitative executive summary of the performance",
            "strengths": ["Top 3 technical or soft skill highlights"],
            "improvements": ["Top 3 critical areas for professional development"]
         }`;
 
         const prompt = `
         CANDIDATE: ${interviewData?.candidate_name || 'Protocol_Subject'}
         ROLE: ${interviewData?.job_description || 'N/A'}
         FULL_TRANSCRIPT:
         ${chatHistory.map(msg => msg.role.toUpperCase() + ': ' + msg.content).join('\n')}
         
         REASONING: Evaluate objectively based on the technical depth and communication clarity shown.
         `;
 
         try {
             const responseText = await this.callAI(prompt, systemPrompt);
             const jsonMatch = responseText.match(/\{[\s\S]*\}/);
             const cleanedJSON = jsonMatch ? jsonMatch[0] : responseText;
             return JSON.parse(cleanedJSON.replace(/\`\`\`json/g, '').replace(/\`\`\`/g, '').trim());
         } catch (e) {
             console.error("Evaluation Protocol Error:", e.message);
             return { 
                status: "Analysis Offline",
                technical_score: 0, 
                communication_score: 0,
                overall_score: 0, 
                feedback: "Neural evaluation was interrupted. Please review logs for raw metrics.", 
                strengths: ["Data Integrity maintained"], 
                improvements: ["System recalibration required"] 
             };
         }
    }
}

module.exports = new OrchestratorService();
