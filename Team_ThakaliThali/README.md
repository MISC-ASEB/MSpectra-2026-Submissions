# Voice Agent Hackathon MVP

## Team Details

- Team Name: `ThakaliThali`
- Team Lead: `Mukund Sah` - `BL.SC.U4CSE25046`
- Members:
  - `Piyush Jha` - `BL.SC.U4CSE25166`
  - `Aditya Rauniyar` - `BL.SC.U4CSE25170`

## Assigned Problem Statement

**QUESTION:**

In today’s global and linguistically diverse customer base, businesses often
struggle to provide seamless and efficient customer support across multiple
languages. Traditional call center systems rely heavily on human agents, leading to
increased operational costs, longer response times, and inconsistent service
quality. Customers may call support lines speaking different languages or even
switch between languages within the same conversation, making it challenging for
conventional systems to accurately understand and respond.

This problem focuses on building an intelligent LLM-powered voice agent using
Asterisk that can handle real-time customer interactions. The agent should be
capable of understanding multilingual speech input, identifying the intent of the
caller, and autonomously resolving queries related to order status or lodging
complaints. The system should ensure smooth, natural, and context-aware
conversations regardless of the language(s) used by the customer.

**Key Outcomes Expected from Participants**

- Develop a voice-based AI agent integrated with Asterisk for handling inbound customer calls.
- Enable real-time multilingual speech recognition and understanding, including code-mixed language inputs.
- Accurately classify customer intent into:
  - Order status inquiries
  - Complaint registration
- Provide automated, context-aware responses using an LLM-based system.
- Ensure seamless conversation flow with minimal latency and high accuracy.
- Design the system to be scalable, robust, and adaptable to different languages and accents.
- Optional bonus: sentiment detection, escalation to human agents, or conversation logging for analytics.

## Tech Stack Used

- Python
- FastAPI
- Uvicorn
- Asterisk
- AGI (Asterisk Gateway Interface)
- faster-whisper
- Transformers
- Accelerate
- Hugging Face Inference
- Kokoro TTS
- HTML
- CSS
- JavaScript
- JSON-based mock storage

A multilingual customer-support voice agent built for the hackathon problem statement:

- inbound customer interactions through `Asterisk`
- multilingual and code-mixed speech understanding
- intent classification into:
  - `order status inquiries`
  - `complaint registration`
- automated, context-aware responses
- optional live website demo using the same backend

This repository is designed to be demo-friendly and submission-ready: one backend, two channels.

- `Asterisk` for the telephony requirement
- a browser push-to-talk page for fast live demos and judging

## Problem Statement Fit

The target problem is a multilingual customer-care voice agent that can:

- understand speech across languages and accents
- handle code-mixed interactions
- classify intent accurately
- resolve order-status and complaint flows automatically
- keep conversation flow natural and context-aware
- reduce dependency on human agents for repetitive support cases

Current implemented coverage:

- English + Hindi/Hinglish voice flow
- language selection at the start of the session
- natural speech intent detection
- order-status lookup from sample business data
- complaint capture and registration
- spoken audio responses
- Asterisk AGI integration sample
- website demo on the same API

## Architecture

### High-level architecture

```text
Customer
-> Asterisk inbound call or website microphone
-> FastAPI voice agent backend
-> STT
-> NLU / intent classification
-> conversation engine + business data
-> TTS
-> audio response back to caller
```

### Telephony path

```text
Caller
-> Asterisk
-> AGI script
-> /sessions/start
-> /sessions/{session_id}/audio-turn
-> generated audio playback into call
```

### Website path

```text
Customer browser
-> /sessions/start
-> microphone recording
-> /sessions/{session_id}/audio-turn
-> transcript + reply text + reply audio
```

### Internal backend flow

```text
API layer
-> STT layer
-> NLU layer
-> ConversationEngine
-> Storage / business data
-> TTS layer
-> audio file response
```

## Tech Stack

### Backend

- `Python 3.10+`
- `FastAPI`
- `Uvicorn`
- `Pydantic`
- `python-multipart`
- `requests`

### Speech-to-Text

- `faster-whisper`
- optional Hugging Face hosted inference

### NLU / Intent Understanding

- built-in heuristic multilingual NLU
- optional local `transformers`-based Qwen
- optional local Qwen Omni

### Text-to-Speech

- Hugging Face hosted inference via `huggingface_hub`
- optional Windows SAPI voice
- optional Piper
- optional Indic Parler TTS
- optional Qwen Omni TTS

### Telephony

- `Asterisk`
- AGI integration via Python script

### Frontend

- plain `HTML`
- vanilla `JavaScript`
- browser `MediaRecorder` / `getUserMedia`

### Data / Storage

- JSON-based mock business data
- JSON complaint logging

## Python Dependencies

Core packages in the repo:

- `fastapi`
- `uvicorn[standard]`
- `pydantic`
- `python-multipart`
- `requests`
- `faster-whisper`
- `transformers`
- `accelerate`
- `soundfile`
- `pywin32` on Windows

See:

- [requirements.txt](D:\Voice%20Agent\requirements.txt)
- [pyproject.toml](D:\Voice%20Agent\pyproject.toml)

## Supported Backends And Models

The app is configurable and supports multiple backend combinations.

### STT backends

#### 1. `mock`

Used for local mock demos with sidecar `.txt` files.

#### 2. `whisper`

Implemented with `faster-whisper`.

Config:

- `VOICE_AGENT_STT_MODE="whisper"`
- `VOICE_AGENT_WHISPER_MODEL`
- `VOICE_AGENT_WHISPER_DEVICE`
- `VOICE_AGENT_WHISPER_COMPUTE_TYPE`

Recommended current setting:

- model: `small`
- device: `cpu`
- compute type: `int8`

Supported/used model names:

- `small`
- `large-v3`
- `large-v3-turbo`

#### 3. `hf_inference`

Token-backed hosted STT path through Hugging Face router.

Config:

- `VOICE_AGENT_STT_MODE="hf_inference"`
- `VOICE_AGENT_HF_STT_PROVIDER`
- `VOICE_AGENT_HF_STT_MODEL`
- `HF_TOKEN`

Known hosted model path in the code:

- `openai/whisper-large-v3`

### NLU backends

#### 1. `heuristic`

Current recommended hackathon mode.

Features:

- English + Hindi/Hinglish detection
- Devanagari-aware markers
- code-mixed intent matching
- complaint confirmation handling
- order number extraction
- optional sentiment + human escalation flagging

#### 2. `qwen`

Local Qwen extraction backend via Transformers.

Config:

- `VOICE_AGENT_NLU_MODE="qwen"`
- `VOICE_AGENT_QWEN_MODEL`

Default model:

- `Qwen/Qwen2.5-3B-Instruct`

#### 3. `omni`

Local Qwen Omni extraction backend.

Config:

- `VOICE_AGENT_NLU_MODE="omni"`
- `VOICE_AGENT_OMNI_MODEL`
- `VOICE_AGENT_OMNI_DEVICE_MAP`
- `VOICE_AGENT_OMNI_TORCH_DTYPE`
- `HF_TOKEN`

Default model:

- `Qwen/Qwen2.5-Omni-3B`

### TTS backends

#### 1. `mock`

Writes a silent WAV and sidecar text file.

#### 2. `hf_inference`

Current recommended spoken-output mode on this machine.

Config:

- `VOICE_AGENT_TTS_MODE="hf_inference"`
- `VOICE_AGENT_HF_TTS_PROVIDER`
- `VOICE_AGENT_HF_TTS_MODEL`
- `VOICE_AGENT_HF_TTS_VOICE`
- `HF_TOKEN`

Current working setup:

- provider: `replicate`
- model: `hexgrad/Kokoro-82M`
- voice: `am_michael`

#### 3. `sapi`

Windows-native local TTS using `pywin32`.

Config:

- `VOICE_AGENT_TTS_MODE="sapi"`
- `VOICE_AGENT_SAPI_VOICE_HINT`

#### 4. `piper`

Local Piper TTS.

Config:

- `VOICE_AGENT_TTS_MODE="piper"`
- `VOICE_AGENT_PIPER_EXE`
- `VOICE_AGENT_PIPER_VOICE`

#### 5. `indic_parler`

Local model-based TTS for Indian voice output.

Config:

- `VOICE_AGENT_TTS_MODE="indic_parler"`
- `VOICE_AGENT_INDIC_PARLER_MODEL`

Default model:

- `ai4bharat/indic-parler-tts`

#### 6. `omni`

Local Qwen Omni TTS.

Config:

- `VOICE_AGENT_TTS_MODE="omni"`
- `VOICE_AGENT_OMNI_MODEL`
- `VOICE_AGENT_OMNI_VOICE`
- `HF_TOKEN`

Default model:

- `Qwen/Qwen2.5-Omni-3B`

## Current Recommended Demo Stack

This is the setup currently tuned and working for this machine:

- `STT`: local Whisper via `faster-whisper`
- `NLU`: heuristic multilingual intent engine
- `TTS`: Hugging Face hosted Kokoro voice
- `Frontend`: plain HTML push-to-talk page
- `Telephony`: Asterisk AGI sample

## Repo Structure

```text
src/voice_agent/
  api.py
  app.py
  config.py
  console.py
  engine.py
  models.py
  templates.py
  web/
    index.html
  services/
    nlu.py
    nlu_clean.py
    stt.py
    storage.py
    tts.py
data/
  orders.json
  complaints.json
asterisk/
  extensions.conf.sample
  voice_agent_agi.py
scripts/
  list_sapi_voices.py
  setup_local_models.ps1
```

## Core Runtime Components

### API layer

Implemented in [api.py](D:\Voice%20Agent\src\voice_agent\api.py)

Provides:

- `GET /`
- `GET /health`
- `POST /sessions/start`
- `POST /sessions/{session_id}/turn`
- `POST /sessions/{session_id}/audio-turn`
- static audio hosting under `/generated-audio`
- the live web demo at `/`

### Application wiring

Implemented in [app.py](D:\Voice%20Agent\src\voice_agent\app.py)

Responsibilities:

- load settings
- build selected STT/NLU/TTS services
- run text and audio turns
- synthesize response audio

### Conversation engine

Implemented in [engine.py](D:\Voice%20Agent\src\voice_agent\engine.py)

Responsibilities:

- session state
- language menu
- order-status flow
- complaint-registration flow
- confirmation handling
- thank-you closeout handling

### Prompt / text templates

Implemented in [templates.py](D:\Voice%20Agent\src\voice_agent\templates.py)

Responsibilities:

- English/Hindi response templates
- Hindi output normalization
- Romanized Hindi rendering for complaint echoing

### NLU

Implemented mainly in [nlu_clean.py](D:\Voice%20Agent\src\voice_agent\services\nlu_clean.py)

Responsibilities:

- language detection
- intent classification
- order ID extraction
- complaint text extraction
- confirmation detection
- Hinglish and Devanagari handling

### Storage

Implemented in [storage.py](D:\Voice%20Agent\src\voice_agent\services\storage.py)

Responsibilities:

- read sample orders
- save complaints to JSON

## Business Data

Sample business data lives in:

- [orders.json](D:\Voice%20Agent\data\orders.json)
- [complaints.json](D:\Voice%20Agent\data\complaints.json)

Current sample orders include:

- `48291`
- `55120`
- `90017`

## Asterisk Integration

This repo includes:

- [voice_agent_agi.py](D:\Voice%20Agent\asterisk\voice_agent_agi.py)
- [extensions.conf.sample](D:\Voice%20Agent\asterisk\extensions.conf.sample)

### How Asterisk fits the solution

`Asterisk` is the inbound call layer.

It:

- answers the customer call
- invokes the AGI script
- records caller audio
- sends the audio to the Python voice agent API
- receives the generated reply
- plays it back into the call

### AGI loop

The AGI script performs this loop:

1. `POST /sessions/start`
2. play greeting audio
3. `RECORD FILE` for caller speech
4. `POST /sessions/{session_id}/audio-turn`
5. download `audio_url`
6. `STREAM FILE` back to caller
7. repeat until completion or escalation

### AGI environment variables

- `VOICE_AGENT_API_BASE`
- `VOICE_AGENT_TMP_DIR`
- `VOICE_AGENT_RECORD_TIMEOUT_MS`
- `VOICE_AGENT_SILENCE_SECONDS`

### Typical Asterisk setup

1. Copy [voice_agent_agi.py](D:\Voice%20Agent\asterisk\voice_agent_agi.py) into your Asterisk `agi-bin` directory.
2. Make it executable on Linux:

```bash
chmod +x voice_agent_agi.py
```

3. Use a dialplan like [extensions.conf.sample](D:\Voice%20Agent\asterisk\extensions.conf.sample)
4. Start the FastAPI backend
5. Reload the dialplan
6. Call the configured extension

Dialplan example:

```asterisk
[voice-agent-demo]
exten => 7000,1,NoOp(Voice Agent Demo)
 same => n,Answer()
 same => n,AGI(voice_agent_agi.py,http://127.0.0.1:8001)
 same => n,Hangup()
```

## Website Demo

The backend serves a live customer-care page at:

- `http://127.0.0.1:8001/`

Current web flow:

1. enter a 10-digit contact number
2. click `Start Support`
3. choose English or Hindi
4. speak naturally
5. the agent interprets whether the caller wants:
   - order status
   - complaint registration
6. transcript and assistant response appear on screen
7. generated speech plays automatically

This is the fastest judging path because it reuses the same backend as the call flow.

## Configuration

Main settings come from [config.py](D:\Voice%20Agent\src\voice_agent\config.py).

Important environment variables:

- `HF_TOKEN`
- `PYTHONPATH`
- `VOICE_AGENT_MODE`
- `VOICE_AGENT_NLU_MODE`
- `VOICE_AGENT_STT_MODE`
- `VOICE_AGENT_TTS_MODE`
- `VOICE_AGENT_DATA_DIR`
- `VOICE_AGENT_OUTPUT_DIR`
- `VOICE_AGENT_QWEN_MODEL`
- `VOICE_AGENT_OMNI_MODEL`
- `VOICE_AGENT_OMNI_DEVICE_MAP`
- `VOICE_AGENT_OMNI_TORCH_DTYPE`
- `VOICE_AGENT_OMNI_VOICE`
- `VOICE_AGENT_WHISPER_MODEL`
- `VOICE_AGENT_WHISPER_DEVICE`
- `VOICE_AGENT_WHISPER_COMPUTE_TYPE`
- `VOICE_AGENT_HF_STT_MODEL`
- `VOICE_AGENT_HF_STT_PROVIDER`
- `VOICE_AGENT_HF_STT_TIMEOUT`
- `VOICE_AGENT_HF_TTS_MODEL`
- `VOICE_AGENT_HF_TTS_PROVIDER`
- `VOICE_AGENT_HF_TTS_VOICE`
- `VOICE_AGENT_HF_TTS_TIMEOUT`
- `VOICE_AGENT_INDIC_PARLER_MODEL`
- `VOICE_AGENT_PIPER_EXE`
- `VOICE_AGENT_PIPER_VOICE`
- `VOICE_AGENT_SAPI_VOICE_HINT`
- `VOICE_AGENT_CORS_ORIGINS`

See the runnable example in [.env.example](D:\Voice%20Agent\.env.example).

## Initialization And Setup

### Prerequisites

Make sure you have:

- `Python 3.10+`
- `pip`
- a working virtual environment tool via `venv`
- internet access for Python package installation
- `HF_TOKEN` if you want hosted Hugging Face TTS/STT

Optional:

- `Asterisk` if you want to test the telephony path
- microphone access if you want to test the browser demo

### 1. Open the project folder

```powershell
cd "D:\Voice Agent"
```

### 2. Create the virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Set environment variables

You can either:

- set them manually in PowerShell
- or copy values from [.env.example](D:\Voice%20Agent\.env.example)

Recommended working config:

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

### 6. Start the backend

```powershell
py -3 -m uvicorn voice_agent.api:app --host 127.0.0.1 --port 8001
```

### 7. Test the project

Use either:

- website demo: `http://127.0.0.1:8001/`
- API docs: `http://127.0.0.1:8001/docs`
- Asterisk AGI path if telephony is configured

## Quick Start

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Set environment variables

Recommended working config:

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

### 3. Run the API

```powershell
py -3 -m uvicorn voice_agent.api:app --host 127.0.0.1 --port 8001
```

Open:

- `http://127.0.0.1:8001/`
- `http://127.0.0.1:8001/docs`

## Live Demo Phrases

### English order status

```text
Where is my order 48291?
```

### Hindi order status

```text
mera order 48291 ka update kya hai
```

### Complaint registration in Hindi

```text
complaint register karni hai
```

then:

```text
mera order abhi tak nahi aya hai
```

then:

```text
haan
```

### Closing response

```text
thank you
```

or

```text
shukriya
```

## Endpoints

- `GET /health`
- `POST /sessions/start`
- `POST /sessions/{session_id}/turn`
- `POST /sessions/{session_id}/audio-turn`
- `GET /generated-audio/<filename>`

## Current Submission Positioning

Use this framing in the final submission:

- `Asterisk` handles inbound telephony and call control
- `FastAPI` hosts the voice-agent backend
- `Whisper` handles STT
- the multilingual NLU layer handles intent detection
- the flow engine resolves order or complaint requests
- Kokoro TTS returns spoken replies
- the website uses the same backend for a quick live demo

## Notes

- revoke and rotate any `HF_TOKEN` that has ever been pasted into chat or screenshots
- hosted Hugging Face backends may incur provider limits or billing
- the current sample data is mock business data for hackathon demonstration
