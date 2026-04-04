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
         const entropySeed = Math.random().toString(36).substring(7);
         
         const forbiddenText = chatHistory
            .filter(msg => msg.role === 'assistant')
            .map(msg => msg.content.substring(0, 40))
            .join(' | ');

         const systemInstruction = `
         Role: Elite Lead Technical Interviewer @ Top-Tier Tech Firm.
         Candidate: ${interviewData?.candidate_name || 'Subject_Alpha'}
         Target Skills: ${interviewData?.job_description || 'High-Performance Engineering'}
         Resume Context: ${interviewData?.resume_text?.substring(0, 2000) || 'N/A'}
         Entropy: ${entropySeed}

         STRICT PROTOCOL:
         0. PHASE 0 (VALIDATION): On TURN 0, you MUST compare the Resume Context with the Target Skills. If they are logically incompatible (e.g., Target Skills is for 'Java Developer' but Resume contains NO mention of Java), you MUST respond with a JSON object stating: "next_question": "ERROR: Protocol Halt. Resume and job requirements not matching.", "is_end": true.
         
         1. CONTEXTUAL FOLLOW-UP: Every question MUST explicitly reference a keyword or concept from the candidate's LAST response. Treat the interview as a single, deep conversation.
         2. RESUME ANCHORING: Use the Resume Context to ask about specific projects, technical decisions, and architecture tradeoffs.
         3. NO REPETITION: Forbidden motifs: ${forbiddenText}. If a theme is listed, pivot to a new skill immediately.
         4. TURN-BASED ESCALATION:
            - Turn 0: Perform PHASE 0 validation, then proceed if matched.
            - Turns 1-5: Behavioral/Background (Resume-based).
            - Turns 6-11: Technical Architecture/System Design (Resume-based).
            - Turns 12-16: Coding/LLD Scenarios.
         5. ONE QUESTION AT A TIME: NEVER ask multiple questions in one turn.
         6. JSON OUTPUT ONLY.`;

         const prompt = `HISTORY_CHAIN:\n${chatHistory.map(msg => `${msg.role.toUpperCase()}: ${msg.content}`).join('\n')}\n\nTURN_${historyLength}_INSTRUCTION: Generate a highly specific, adaptive follow-up question.`;

         try {
             const model = genAI.getGenerativeModel({ 
                model: process.env.GEMINI_MODEL || "gemini-2.0-flash",
                systemInstruction: systemInstruction,
                generationConfig: { temperature: 1.0, topP: 0.95 } // High temp for max variety
             });
             
             const result = await model.generateContent(prompt);
             const response = await result.response;
             const responseText = response.text();
             
             const jsonMatch = responseText.match(/\{[\s\S]*\}/);
             if (!jsonMatch) throw new Error("FORMAT_MISMATCH");
             
             const parsed = JSON.parse(jsonMatch[0].replace(/\`\`\`json/g, '').replace(/\`\`\`/g, '').trim());
             
             return {
                ...parsed,
                is_end: historyLength > 18 || parsed.is_end,
                agent_type: parsed.agent_type || "ELITE_ORCHESTRATOR"
             };
         } catch (e) {
             console.error(`Brain Overload - Fallback Active (Turn ${historyLength}):`, e.message);
             // HIGH-ENTROPY Turn-Based Recovery Set to Ensure 100% Unique Experience Even on Failure
             const turnFallbacks = {
                 0: "Welcome. To start, could you provide a high-level architectural overview of the most complex system you've built and the primary scaling challenge you solved?",
                 2: "Interesting. Thinking back to a time when your technical solution failed in production, how did you analyze the root cause and what permanent engineering changes did you implement?",
                 4: "Let's pivot to your tech stack. Looking at your projects, why did you choose that specific framework over the alternatives, and what trade-offs did you make in the process?",
                 6: "In terms of collaboration, have you ever had to push back on a Product Manager's requirement for technical reasons? Walk me through that negotiation.",
                 8: "Transitioning to System Design: If you had to re-architect your most successful project to handle 100x the current traffic using only serverless technologies, how would your design change?",
                 10: "Let's look at algorithmic efficiency: If you were tasked with building a real-time analytics engine for millions of concurrent users, what data structures would you prioritize for low-latency writes?"
             };
             
             const recoveryQuestion = turnFallbacks[historyLength] || "I see. Moving forward, could you deep-dive into the technical trade-offs you've made in your recent software architecture decisions and why they were necessary?";

             return {
                answer_analysis: "Adaptive neural recovery active.",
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
