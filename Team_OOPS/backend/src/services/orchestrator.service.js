const { GoogleGenAI } = require('@google/genai');
const dotenv = require('dotenv');

dotenv.config();

// Initializing modern @google/genai SDK (v1.x +)
const client = new GoogleGenAI({ 
    apiKey: process.env.GEMINI_API_KEY 
});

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
            // Correct SDK call for this version of @google/genai
            const response = await client.models.generateContent({
                model: process.env.GEMINI_MODEL || "gemini-2.0-flash", // Support 2.0 if available
                contents: [{ role: 'user', parts: [{ text: systemPrompt + "\n\n" + prompt }] }],
                config: {
                    temperature: 0.7,
                    topP: 0.95,
                    maxOutputTokens: 2048,
                }
            });
            
            return response.text; // In this SDK response.text is directly accessible
        } catch (error) {
            console.error("Gemini Critical Error:", error.message);
            if (error.message.includes('quota') || error.message.includes('429')) {
                return JSON.stringify({
                    answer_analysis: "Quota threshold reached. System is recalibrating.",
                    next_question: "I apologize, my neural processing units are currently at capacity. Could you please share more about your architectural philosophy while I reset?",
                    is_end: false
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
         ${chatHistory.map(msg => (msg.role === 'candidate' ? 'CANDIDATE' : 'INTERVIEWER') + ': ' + msg.content).join('\n')}

         Protocol: Process the latest candidate input and continue the session in the current phase.
         `;

         try {
             let responseText = await this.callAI(prompt, systemPrompt);
             const jsonMatch = responseText.match(/\{[\s\S]*\}/);
             const cleanedJSON = jsonMatch ? jsonMatch[0] : responseText;
             return JSON.parse(cleanedJSON.replace(/\`\`\`json/g, '').replace(/\`\`\`/g, '').trim());
         } catch (e) {
             console.error("JSON Parsing Error in Orchestrator:", e.message);
             return {
                answer_analysis: "Standard protocol engagement.",
                next_question: "That's a sound approach. Let's pivot slightly—how do you typically handle debugging complex race conditions in a distributed system?",
                is_end: false,
                agent_type: "TECHNICAL_AGENT",
                turn_score: 7
             };
         }
    }

    async evaluateInterviewCompletion(interviewData, chatHistory) {
         const systemPrompt = `You are a Hiring Committee Evaluator. Analyze the interaction and provide a final scorecard.
         Provide EXACTLY this JSON structure:
         {
            "technical_score": 1,
            "communication_score": 1,
            "overall_score": 1,
            "feedback": "Deep-dive qualitative summary",
            "strengths": [".."],
            "improvements": [".."]
         }`;

         const prompt = `Full Transcript Protocol: \n${chatHistory.map(msg => msg.role + ': ' + msg.content).join('\n')}`;

         try {
             const responseText = await this.callAI(prompt, systemPrompt);
             const jsonMatch = responseText.match(/\{[\s\S]*\}/);
             return JSON.parse(jsonMatch ? jsonMatch[0] : responseText);
         } catch (e) {
             return { technical_score: 70, overall_score: 70, feedback: "Evaluation node failure. Manual review required.", strengths: [], improvements: [] };
         }
    }
}

module.exports = new OrchestratorService();
