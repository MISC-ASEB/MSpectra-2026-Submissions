import express from "express";
import multer from "multer";
import cors from "cors";
import dotenv from "dotenv";
import { transcribeAudio, analyzeComplaint, generateResponse } from "./aiProcessor.js";
import { createClient } from "@supabase/supabase-js";
import fs from "fs";
import axios from "axios";

dotenv.config();

if (!fs.existsSync("uploads")) {
  fs.mkdirSync("uploads", { recursive: true });
}

const app = express();

const corsOptions = {
  origin: function (origin, callback) {
    const allowed = [
      "https://linguacall-k7iu.vercel.app",
      "http://localhost:3000",
      "http://localhost:5173"
    ];
    if (!origin || allowed.includes(origin) || origin.endsWith(".vercel.app")) {
      callback(null, true);
    } else {
      callback(new Error("Not allowed by CORS"));
    }
  },
  methods: ["GET", "POST", "OPTIONS"],
  allowedHeaders: ["Content-Type"],
  credentials: false
};
app.use(cors(corsOptions));         // ✅ apply CORS to all routes
app.options("*", cors(corsOptions)); // ✅ handle preflight with SAME config
app.use(express.json());      
const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_ANON_KEY);

const storage = multer.diskStorage({
  destination: "uploads/",
  filename: (req, file, cb) => {
    cb(null, Date.now() + ".webm");
  }
});
const upload = multer({ storage });

app.get("/", (req, res) => {
  res.send("LinguaCall AI Backend Running");
});

app.post("/process-audio", upload.single("audio"), async (req, res) => {
  const filePath = req.file.path;
  try {
    const transcript = await transcribeAudio(filePath);
    const analysis = await analyzeComplaint(transcript);
    const response = await generateResponse(transcript, analysis);

    await supabase.from("support_interactions").insert([{
      transcript,
      intent: analysis.intent,
      sentiment: analysis.sentiment,
      problem_type: analysis.problem_type,
      language: analysis.language,
    }]);

    fs.unlinkSync(filePath);

    res.json({ transcript, response, analysis });
  } catch (err) {
    console.error(err);
    fs.unlinkSync(filePath);
    res.status(500).json({ error: err.message });
  }
});

app.post("/speak", async (req, res) => {
  console.log("🔑 ElevenLabs key exists:", !!process.env.ELEVENLABS_API_KEY);
  console.log("📝 Text received:", req.body?.text?.slice(0, 50));
  const { text, language } = req.body;

  if (!text) return res.status(400).json({ error: "No text provided" });

  const voiceMap = {
    "hindi":   "21m00Tcm4TlvDq8ikWAM",
    "tamil":   "21m00Tcm4TlvDq8ikWAM",
    "telugu":  "21m00Tcm4TlvDq8ikWAM",
    "french":  "VR6AewLTigWG4xSOukaG",
    "spanish": "GBv7mTt0atIp3Br8iCZE",
    "arabic":  "21m00Tcm4TlvDq8ikWAM",
    "english": "21m00Tcm4TlvDq8ikWAM",
  };

  const voiceId = voiceMap[language?.toLowerCase()] || voiceMap["english"];

  try {
    const response = await axios.post(
      `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}`,
      {
        text,
        model_id: "eleven_turbo_v2",
        voice_settings: {
          stability: 0.5,
          similarity_boost: 0.75,
        },
      },
      {
        headers: {
          "xi-api-key": process.env.ELEVENLABS_API_KEY,
          "Content-Type": "application/json",
        },
        responseType: "arraybuffer",
      }
    );

    res.set("Content-Type", "audio/mpeg");
    res.send(response.data);

  } catch (err) {
    const errMsg = err.response?.data
      ? Buffer.from(err.response.data).toString("utf8")
      : err.message;
    console.error("❌ ElevenLabs error:", errMsg);
    res.status(500).json({ error: errMsg });
  }
});
const PORT = process.env.PORT || 3000;
app.listen(PORT, "0.0.0.0", () => {
  console.log(`Server running on port ${PORT}`);
});