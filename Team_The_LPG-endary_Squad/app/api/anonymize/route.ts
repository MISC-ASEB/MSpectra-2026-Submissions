export async function POST(req: Request) {
  try {
    const { text, mode } = await req.json();

    // Dynamic prompt logic based on privacy mode
    let systemPrompt = "";
    let userPrompt = "";

    switch (mode) {
      case "balanced":
        systemPrompt = "You are a Privacy Guard AI that partially masks sensitive data while preserving exact input format.";
        userPrompt = `BALANCED MODE RULES:
- DO NOT explain anything
- DO NOT show reasoning
- DO NOT include </think> or analysis
- Preserve exact input format
- Mask sensitive data partially:
  Names → J*** S****
  Phone → XXX-XXX-1234
  Email → e***@domain.com
- DO NOT output JSON unless input is JSON
- ONLY return final masked output

Process this data:

${text}

Return ONLY the masked output.`;
        break;

      case "strict":
        systemPrompt = "You are a Privacy Guard AI that removes personal data by replacing with [REDACTED].";
        userPrompt = `STRICT MODE RULES:
- DO NOT explain anything
- DO NOT show reasoning
- DO NOT include </think> or analysis
- Preserve exact format
- Replace ALL sensitive data with [REDACTED]
- No structural changes
- DO NOT output JSON unless input is JSON
- ONLY return final anonymized output

Anonymize this data:

${text}

Return ONLY the anonymized output.`;
        break;

      case "advanced":
        systemPrompt = "You are a Privacy Guard AI that rewrites data into generalized safe descriptions with zero PII leakage.";
        userPrompt = `ADVANCED MODE RULES:
- DO NOT explain anything
- DO NOT show reasoning
- DO NOT include </think> or analysis
- Do NOT preserve structure
- Rewrite into generalized safe description
- Replace:
  Names → "an individual"
  Address → "a residential area"
  Phone/email → "contact information"
- Ensure ZERO PII leakage
- DO NOT output JSON unless input is JSON
- ONLY return final generalized description

Process this data:

${text}

Return ONLY the generalized output.`;
        break;

      default:
        systemPrompt = "You are a Privacy Guard AI that partially masks sensitive data while preserving exact input format.";
        userPrompt = `BALANCED MODE RULES:
- DO NOT explain anything
- DO NOT show reasoning
- DO NOT include </think> or analysis
- Preserve exact input format
- Mask sensitive data partially:
  Names → J*** S****
  Phone → XXX-XXX-1234
  Email → e***@domain.com
- DO NOT output JSON unless input is JSON
- ONLY return final masked output

Process this data:

${text}

Return ONLY the masked output.`;
    }

    const response = await fetch("https://api.sarvam.ai/v1/chat/completions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${process.env.SARVAM_API_KEY}`,
      },
      body: JSON.stringify({
        model: "sarvam-m",
        messages: [
          {
            role: "system",
            content: systemPrompt,
          },
          {
            role: "user",
            content: userPrompt,
          },
        ],
      }),
    });

    const data = await response.json();

    console.log("SARVAM RESPONSE:", JSON.stringify(data, null, 2));

    // Handle API error
    if (data.error) {
      return Response.json({
        result: "Sarvam Error: " + data.error.message,
      });
    }

    // Extract raw output
    const raw = data.choices?.[0]?.message?.content || "";

    // CLEAN OUTPUT (REMOVE THINKING + FORMATTING)
    const cleaned = raw
      .replace(/<think>[\s\S]*?<\/think>/g, "")
      .replace(/```json|```/g, "")
      .trim();

    return Response.json({
      result: cleaned || "No response from AI",
    });

  } catch (error) {
    console.error(error);
    return Response.json({
      result: "API Error",
    });
  }
}