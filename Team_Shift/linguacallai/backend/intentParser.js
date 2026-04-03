const axios = require("axios");

exports.parseIntent = async (text) => {
  try {
    const res = await axios.post(
      "https://api.sarvam.ai/v1/chat/completions",
      {
        messages: [{
          role: "user",
          content: `Return JSON with intent, sentiment, complaint_type, urgency for: "${text}"`
        }]
      }
    );

    return JSON.parse(res.data.choices[0].message.content);
  } catch {
    return {
      intent: "unknown",
      sentiment: "neutral",
      complaint_type: "general",
      urgency: "low"
    };
  }
};