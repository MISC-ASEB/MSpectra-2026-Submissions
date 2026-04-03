const { SarvamAIClient } = require("sarvamai");
const fs = require("fs");

const client = new SarvamAIClient({
  apiSubscriptionKey: process.env.SARVAM_API_KEY,
});

// =============================
// 🎤 SPEECH → TEXT
// =============================
exports.speechToText = async (filePath) => {
  try {
    console.log("👉 Calling Sarvam STT...");

    const audioBuffer = fs.readFileSync(filePath);

    const res = await client.audio.transcriptions({
      file: audioBuffer,
      model: "sarvam-stt",
    });

    console.log("✅ STT RAW:", res);

    return res.text || "";

  } catch (err) {
    console.error("❌ STT ERROR:", err.response?.data || err);
    throw err;
  }
};


// =============================
// 🤖 TEXT → RESPONSE (LLM)
// =============================
exports.generateResponse = async (text) => {
  try {
    console.log("👉 Calling Sarvam CHAT...");

    const res = await client.chat.completions({
      model: "sarvam-m",
      messages: [
        {
          role: "system",
          content: "You are a helpful customer support agent.",
        },
        {
          role: "user",
          content: text,
        },
      ],
    });

    console.log("✅ CHAT RAW:", res);

    return res?.choices?.[0]?.message?.content || "No response";

  } catch (err) {
    console.error("❌ CHAT ERROR:", err.response?.data || err);
    throw err;
  }
};


// =============================
// 🔊 TEXT → SPEECH
// =============================
exports.textToSpeech = async (text) => {
  try {
    console.log("👉 Calling Sarvam TTS...");

    const res = await client.audio.speech({
      input: text,
      voice: "female",
    });

    return res.audio;

  } catch (err) {
    console.error("❌ TTS ERROR:", err.response?.data || err);
    throw err;
  }
};