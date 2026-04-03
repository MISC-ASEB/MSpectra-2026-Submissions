require("dotenv").config();

const express = require("express");
const multer = require("multer");
const fs = require("fs");
const { execSync } = require("child_process");

const {
  speechToText,
  generateResponse,
  textToSpeech,
} = require("./sarvamService");

const { parseIntent } = require("./intentParser");
const { storeInteraction } = require("./memoryService");

const app = express();
const upload = multer({ dest: "uploads/" });

console.log("API KEY:", process.env.SARVAM_API_KEY || "❌ NOT LOADED");


// =============================
// 🧪 TEST ROUTE (TEXT ONLY)
// =============================
app.get("/test", async (req, res) => {
  try {
    const text = "My order is delayed and I am frustrated";

    console.log("INPUT:", text);

    const parsed = await parseIntent(text);
    console.log("PARSED:", parsed);

    const response = await generateResponse(text);
    console.log("LLM RESPONSE:", response);

    res.send(response);

  } catch (err) {
    console.error("TEST ERROR:", err.response?.data || err);
    res.status(500).send("Test Failed");
  }
});


// =============================
// 🎤 AUDIO PIPELINE (REAL)
// =============================
app.post("/process-audio", upload.single("audio"), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).send("No audio uploaded");
    }

    const inputPath = req.file.path;
    console.log("📁 FILE RECEIVED:", inputPath);

    // 🎤 STT
    const text = await speechToText(inputPath);
    console.log("🗣 TRANSCRIBED:", text);

    if (!text) {
      throw new Error("Empty transcription");
    }

    // 🧠 Intent
    const parsed = await parseIntent(text);
    console.log("PARSED:", parsed);

    // 🤖 LLM
    const aiResponse = await generateResponse(text);
    console.log("AI RESPONSE:", aiResponse);

    // 🔊 TTS
    const base64Audio = await textToSpeech(aiResponse);

    fs.writeFileSync("temp.wav", Buffer.from(base64Audio, "base64"));

    execSync("ffmpeg -y -i temp.wav -ar 8000 -ac 1 output.wav");

    // 💾 Store
    await storeInteraction({
      user_id: "call-user",
      transcript: text,
      ...parsed,
    });

    res.download("output.wav");

  } catch (err) {
    console.error("❌ PROCESS ERROR:", err.response?.data || err);
    res.status(500).send("Processing Failed");
  }
});


// =============================
app.listen(5000, () => {
  console.log("🚀 Server running on http://localhost:5000");
});