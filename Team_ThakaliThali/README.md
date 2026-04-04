# Voice Agent Hackathon MVP

## Submission Links

- Presentation (PPT): [Google Slides PPTX](https://docs.google.com/presentation/d/1mewcVF2ZLdl8TbnVs69H_VMZZixWvujK/edit?usp=sharing&ouid=116712778319680345535&rtpof=true&sd=true)
- Demo Video: [Google Drive Video](https://drive.google.com/file/d/14seM1zthRDEH57_kIxCMMGGuLN3LJOC0/view?usp=sharing)

## Team Details

- Team Name: `ThakaliThali`
- Team Lead: `Mukund Sah` - `BL.SC.U4CSE25046`
- Member: `Piyush Jha` - `BL.SC.U4CSE25166`
- Member: `Aditya Rauniyar` - `BL.SC.U4CSE25170`

## Assigned Problem Statement

Build an intelligent LLM-powered voice agent using Asterisk that can handle real-time multilingual customer interactions, identify caller intent, and autonomously resolve:

- Order status inquiries
- Complaint registration

The solution should support multilingual and code-mixed speech, maintain natural conversation flow, and reduce dependency on human agents for repetitive support tasks.

## Project Summary

This project is a multilingual customer-care voice agent with two demo channels:

- `Asterisk` call flow for the telephony requirement
- `Browser-based website` for live hackathon demos

The backend supports English, Hindi, and Hinglish input, classifies user intent, looks up mock order data, registers complaints, and returns spoken responses.

## Tech Stack Used

- Python
- FastAPI
- Uvicorn
- Asterisk
- AGI (Asterisk Gateway Interface)
- faster-whisper
- Hugging Face Inference
- Kokoro TTS
- HTML
- CSS
- JavaScript
- MediaRecorder API
- JSON mock storage
- ngrok

## Models Used

- Speech-to-Text: `Whisper Small` via `faster-whisper`
- Text-to-Speech: `hexgrad/Kokoro-82M` via Hugging Face Inference using the `replicate` provider
- Intent Understanding: multilingual heuristic intent engine for English, Hindi, and Hinglish

## Architecture

```text
Customer
-> Website microphone or Asterisk inbound call
-> FastAPI backend
-> Speech-to-Text
-> Intent detection and conversation engine
-> Order / complaint handling
-> Text-to-Speech
-> Spoken response back to the user
```

## Repository Structure

```text
src/voice_agent/
  api.py
  app.py
  config.py
  engine.py
  templates.py
  services/
  web/
data/
  orders.json
  complaints.json
asterisk/
  voice_agent_agi.py
  extensions.conf.sample
```

## Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Set environment variables

```powershell
$env:HF_TOKEN="YOUR_NEW_TOKEN"
$env:PYTHONPATH="src"

$env:VOICE_AGENT_MODE="mock"
$env:VOICE_AGENT_NLU_MODE="heuristic"

$env:VOICE_AGENT_DATA_DIR="data"
$env:VOICE_AGENT_OUTPUT_DIR="generated_audio"

$env:VOICE_AGENT_STT_MODE="whisper"
$env:VOICE_AGENT_WHISPER_MODEL="small"
$env:VOICE_AGENT_WHISPER_DEVICE="cpu"
$env:VOICE_AGENT_WHISPER_COMPUTE_TYPE="int8"

$env:VOICE_AGENT_TTS_MODE="hf_inference"
$env:VOICE_AGENT_HF_TTS_PROVIDER="replicate"
$env:VOICE_AGENT_HF_TTS_MODEL="hexgrad/Kokoro-82M"
$env:VOICE_AGENT_HF_TTS_VOICE="am_michael"
```

### 3. Run the backend

```powershell
py -3 -m uvicorn voice_agent.api:app --host 127.0.0.1 --port 8001
```

## How To Test

- Website demo: `http://127.0.0.1:8001/`
- API docs: `http://127.0.0.1:8001/docs`
- Health check: `http://127.0.0.1:8001/health`

### Sample demo phrases

- English order status: `Where is my order 48291?`
- Hindi order status: `mera order 48291 ka update kya hai`
- Complaint flow:
  - `complaint register karni hai`
  - `mera order abhi tak nahi aya hai`
  - `haan`

## Website Demo Flow

- Enter a 10-digit contact number
- Click `Start Support`
- Select `English` or `Hindi`
- Speak naturally into the browser
- The backend transcribes, classifies intent, and responds with text and generated speech

## Asterisk Integration

This repository includes:

- `asterisk/voice_agent_agi.py`
- `asterisk/extensions.conf.sample`

Asterisk acts as the inbound call layer and forwards audio turns to the same FastAPI backend used by the website demo.

## Public Demo Access

For remote demos, the backend can be exposed from the local machine using `ngrok`:

```powershell
py -3 -m uvicorn voice_agent.api:app --host 0.0.0.0 --port 8001
ngrok http 8001
```

Share the generated public HTTPS URL for live testing.

## Notes

- Use only mock data for demos.
- Keep the Hugging Face token private and rotate it if it has been exposed.
- Ensure the PPT and video links above are public before final submission.
