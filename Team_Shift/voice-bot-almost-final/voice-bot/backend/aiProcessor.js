import "dotenv/config"; 
import Groq from "groq-sdk";
import fs from "fs";
import axios from "axios";
import dotenv from "dotenv";
dotenv.config();

const groq = new Groq({ apiKey: process.env.GROQ_API_KEY });

export async function transcribeAudio(filePath) {
  const transcription = await groq.audio.transcriptions.create({
    file: fs.createReadStream(filePath),
    model: "whisper-large-v3",
  });
  return transcription.text;
}

export async function analyzeComplaint(transcript) {
  const res = await axios.post(
    "https://openrouter.ai/api/v1/chat/completions",
    {
      model: process.env.OPENROUTER_MODEL,
      messages: [
        {
          role: "user",
          content: `Analyze the following customer complaint. 
Detect the exact language the customer is speaking in (e.g. english, hindi, tamil, french, spanish, arabic).
Extract these fields:
- intent
- problem_type  
- sentiment (angry, frustrated, neutral, happy)
- language (the actual language name in lowercase, e.g. "hindi" not "Hindi" not "hi")

Return JSON only, no explanation, no markdown.

Complaint: ${transcript}`,
        },
      ],
    },
    {
      headers: {
        Authorization: `Bearer ${process.env.OPENROUTER_API_KEY}`,
        "Content-Type": "application/json",
      },
    }
  );

  const text = res.data.choices[0].message.content;
  const clean = text.replace(/```json|```/g, "").trim();
  return JSON.parse(clean);
}

export async function generateResponse(transcript, analysis) {
  const res = await axios.post(
    "https://openrouter.ai/api/v1/chat/completions",
    {
      model: process.env.OPENROUTER_MODEL,
      messages: [
        {
          role: "user",
          content: `You are a multilingual e-commerce customer support agent.
Customer message: "${transcript}"
Detected language: ${analysis.language}
Issue type: ${analysis.problem_type}

STRICT RULES:
- Reply ONLY in ${analysis.language}
- Do NOT use English if language is not English
- Keep reply under 3 sentences
- Be helpful and polite`,
        },
      ],
    },
    {
      headers: {
        Authorization: `Bearer ${process.env.OPENROUTER_API_KEY}`,
        "Content-Type": "application/json",
      },
    }
  );

  return res.data.choices[0].message.content;
}