const orchestratorService = require('./orchestrator.service');

class CodeEvalService {
    /**
     * Executes (simulates) code using the active AI provider.
     * This bypasses the need for a whitelisted sandbox like Piston
     * while providing rapid, high-quality results for interviews.
     */
    async executeCode(code, language, testCases = []) {
        try {
            const prompt = `
            Task: Act as a code execution engine for ${language}.
            Code to Execute:
            \`\`\`${language}
            ${code}
            \`\`\`
            
            Test Cases (if any): ${JSON.stringify(testCases)}
            
            Instructions:
            1. Analyze the code as a real compiler/interpreter.
            2. If there are syntax errors, provide the stderr output.
            3. If the code is logic-correct, provide the stdout output.
            4. Be extremely precise. No commentary, only the output.
            
            Provide EXACTLY this JSON structure:
            {
               "success": <boolean>,
               "output": "The console output or error message",
               "error": <boolean true if crashed/syntax error>
            }
            `;

            const systemPrompt = "You are a highly precise code execution sandbox. Return ONLY pure JSON.";

            const responseText = await orchestratorService.callAI(prompt, systemPrompt);
            
            // Extract JSON if model includes preamble
            let cleanedJSON = responseText;
            const jsonMatch = responseText.match(/\{[\s\S]*\}/);
            if (jsonMatch) {
               cleanedJSON = jsonMatch[0];
            }
            cleanedJSON = cleanedJSON.replace(/\`\`\`json/g, '').replace(/\`\`\`/g, '').trim();
            
            const result = JSON.parse(cleanedJSON);
            
            return {
                success: result.success !== undefined ? result.success : true,
                output: result.output || '',
                error: result.error || false
            };

        } catch (error) {
            console.error("AI Code Simulation Error: ", error);
            return {
                success: false,
                output: 'Simulation error while executing code. Please try again.',
                error: true
            };
        }
    }
}

module.exports = new CodeEvalService();
