export async function POST(req: Request) {
  try {
    const { text } = await req.json();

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
            content:
              "You are a Privacy Guard AI that removes personal data and returns ONLY clean anonymized JSON.",
          },
          {
            role: "user",
            content: `STRICT RULES:
- DO NOT explain anything
- DO NOT show reasoning
- DO NOT include <think> or analysis
- ONLY return final anonymized JSON

Anonymize this data:

${text}

Return ONLY the anonymized output.`,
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

    // 🔥 CLEAN OUTPUT (REMOVE THINKING + FORMATTING)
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