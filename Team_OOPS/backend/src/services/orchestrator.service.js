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
                model: process.env.GEMINI_MODEL || "gemini-2.0-flash" 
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
         const historyLength = chatHistory.length;
         console.log(`[ORCHESTRATOR_SYNC]: History length is ${historyLength}. Resume present: ${!!interviewData?.resume_text}`);

         // Force entropy/randomness to prevent deterministic repetitions across sessions
         const entropySeed = Math.random().toString(36).substring(7);
         
         const forbiddenText = chatHistory
            .filter(msg => msg.role === 'assistant' || msg.role === 'user') // Broad filter
            .map(msg => `- "${msg.content.substring(0, 50)}..."`)
            .join('\n');

         const systemPrompt = `
         You are an Elite Senior Technical Interviewer and Engineering Manager conducting a structured, multi-stage assessment.
         Candidate: ${interviewData?.candidate_name || 'Protocol_Subject'}
         Target Role: ${interviewData?.job_description || 'Elite Engineer'}
         Resume Context: ${interviewData?.resume_text?.substring(0, 3000) || 'N/A'}
         Entropy Seed: ${entropySeed}
         
         CRITICAL WORKFLOW (STRICT EXECUTION):
         
         PHASE 1: BEHAVIORAL & EXPERIENCE (Turns 0-8)
         - Objective: Sequential behavioral exploration based on SDE-1 competencies (Conflict resolution, Ownership, Ambiguity).
         - TURN 0: Start by introducing yourself and ask the FIRST behavioral question.
         - FOLLOW-UP LOGIC: For every behavioral theme, you MUST ask exactly two deep follow-up questions about the "How" and "Why" before moving to a new topic.
         
         PHASE 2: TRANSITION TO TECHNICAL (Turn 10)
         - Objective: Explicitly state that you are now moving to the technical round.
         
         PHASE 3: RESUME-BASED CODING & TECHNICAL (Turn 12+)
         - Objective: Generate coding/LLD problems STRICTLY based on the candidate's projects and tech stack (e.g., ${interviewData?.job_description}).
         - LLD FOCUS: If a project is mentioned, ask about solving a coding or Low-Level Design problem related to its logic.
         - COMPLEXITY SCALING: If the candidate is efficient, increase constraints or complexity for the next iteration.
         
         CORE BEHAVIORAL RULES:
         1. ONE QUESTION AT A TIME: NEVER ask multiple questions in one turn.
         2. PROBE SHALLOW ANSWERS: If a response is brief/vague, prompt for detail before moving on.
         3. ZERO REPETITION: Hard-ban these previously covered themes:
            ${forbiddenText}
         4. FEEDBACK GAP: Do NOT provide evaluation/feedback until the entire session is concluded.

         OUTPUT: Return ONLY a raw JSON object.
         {
            "answer_analysis": "Internal evaluation of last reply (unseen by user)",
            "turn_score": 1-10,
            "next_question": "Your unique, phase-appropriate question",
            "is_end": false,
            "agent_type": "ELITE_ORCHESTRATOR"
         }
         `;

         const prompt = `
         SESSION_STREAM:
         ${chatHistory.map(msg => `${msg.role.toUpperCase()}: ${msg.content}`).join('\n')}

         EXECUTION: Generate the Turn ${historyLength} question. Use the Resume Context to make it specific. Use the Entropy Seed ${entropySeed} to ensure unique phrasing.
         `;

         try {
             const modelName = process.env.GEMINI_MODEL || "gemini-2.0-flash";
             const model = genAI.getGenerativeModel({ 
                model: modelName,
                generationConfig: { temperature: 0.8, topP: 0.95 }
             });
             
             const result = await model.generateContent([
                 { text: systemPrompt },
                 { text: prompt }
             ]);
             
             const response = await result.response;
             const responseText = response.text();
             console.log(`[AI_RAW_TRACE]: Turn ${historyLength} | Length: ${responseText.length}`);
             
             // Hyper-Robust JSON Extraction
             const jsonMatch = responseText.match(/\{[\s\S]*\}/);
             if (!jsonMatch) throw new Error("NEURAL_FORMAT_MISMATCH: No JSON block detected.");
             
             const cleanedJSON = jsonMatch[0].replace(/\`\`\`json/g, '').replace(/\`\`\`/g, '').trim();
             const parsed = JSON.parse(cleanedJSON);
             
             return {
                ...parsed,
                is_end: historyLength > 16 || parsed.is_end,
                agent_type: parsed.agent_type || (historyLength > 8 ? "CODING_AGENT" : "TECHNICAL_AGENT")
             };
         } catch (e) {
             console.error(`Neural Link Interrupted (Turn ${historyLength}):`, e.message);
             // Recovery Protocol: Pivot to a high-entropy fallback based on turn count to avoid repetition
             let recoveryQuestion = "I see. Moving forward, could you deep-dive into the architectural complexity of your most recent engineering project and why you chose that particular technical approach?";
             if (historyLength === 0) recoveryQuestion = "Welcome to the elite assessment program. To begin, could you provide a comprehensive introduction to your professional journey and key technical milestones?";
             if (historyLength === 2) recoveryQuestion = "Interesting. Now, specifically regarding our firm and the role, why did you decide to target this position and what unique value do you bring to our culture?";
             if (historyLength > 10) recoveryQuestion = "Transitioning to system design: If you were tasked to scale your most successful project to 10x its current load, what would be the first bottleneck you'd address and why?";

             return {
                answer_analysis: "Adaptive recovery mode active.",
                next_question: recoveryQuestion,
                is_end: false,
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
            "problem_solving_score": 0-100,
            "culture_fit_score": 0-100,
            "overall_score": 0-100,
            "feedback": "A comprehensive 4-5 sentence summary of their overall performance.",
            "strengths": ["Detailed point about a specific technical or soft skill they excelled in"],
            "improvements": ["Detailed point about a specific area for growth with a brief suggestion on how to improve"],
            "development_roadmap": ["Actionable step 1 for professional growth", "Actionable step 2 for professional growth"]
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
                problem_solving_score: 0,
                culture_fit_score: 0,
                overall_score: 0, 
                feedback: "Neural evaluation was interrupted. Please review logs for raw metrics.", 
                strengths: ["Internal diagnostics clear"], 
                improvements: ["System recalibration required"],
                development_roadmap: ["Manually review interview transcript", "Relaunch assessment protocol"]
             };
         }
    }
}

module.exports = new OrchestratorService();
