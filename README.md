# 🎙️ Project Epstein - MSpectra Hackathon 2026

## 👥 Team Information
* **Team Name:** Project Epstein
* **Members:** 
  * Shivam Verma
  * Vastav Sarkar
  * Ayush Kumar Singh
  * Ayush Kumar Dubey

---

## 🏢 Assigned Problem Statement
**Company:** TB Solutions

### The Challenge
In today’s global and linguistically diverse customer base, businesses often struggle to provide seamless and efficient customer support across multiple languages. Traditional call center systems rely heavily on human agents, leading to increased operational costs, longer response times, and inconsistent service quality. Customers may call support lines speaking different languages or even switch between languages within the same conversation, making it challenging for conventional systems to accurately understand and respond.

### Our Solution
We built an intelligent LLM-powered voice agent using Asterisk that handles real-time customer interactions. The agent is capable of understanding multilingual speech input, identifying the intent of the caller, and autonomously resolving queries related to order status or lodging complaints. The system ensures smooth, natural, and context-aware conversations regardless of the language(s) used by the customer.

### Key Outcomes Expected & Achieved
* Developed a voice-based AI agent integrated with Asterisk for handling inbound customer calls.
* Enabled real-time multilingual speech recognition and understanding, including code-mixed language inputs.
* Accurately classified customer intent into:
  * Order status inquiries
  * Complaint registration
* Provided automated, context-aware responses using an LLM-based system.
* Ensured seamless conversation flow with minimal latency and high accuracy.
* Designed a scalable, robust, and adaptable system for different languages and accents.

---

## 🛠️ Tech Stack Used

**💻 Core Languages**
* **JavaScript / Node.js** (v24+)
* **Python 3**
* **HTML5 & CSS3**

**🧠 AI & Machine Learning**
* **Groq API:** Cloud LLM (`llama-3.3-70b-versatile`) for lightning-fast intent recognition, slot filling, and real-time sentiment analysis.
* **Ollama (Llama 3):** Local LLM processing fallback and pipeline generation.
* **Whisper:** High-fidelity Speech-to-Text (STT) conversion.
* **Piper / Coqui:** Fast, local Text-to-Speech (TTS) generation.

**⚙️ Backend & APIs**
* **FastAPI (Python):** Serves the REST API, chat session logic, and static frontend files.
* **Node.js:** Handles the telephony, raw audio processing, and local AI scripts.
* **Uvicorn:** ASGI web server for running the FastAPI application.
* **Pydantic:** Enforces strict data validation for incoming API requests.

**📞 Telephony & Audio Processing**
* **Asterisk:** PBX system for handling VoIP calls.
* **ARI (Asterisk REST Interface):** Call control and routing via the `ari-client` Node.js library.
* **UDP Sockets & RTP Streaming:** Real-time external media streaming (`slin` format) from Asterisk.
* **Raw Audio Manipulation:** On-the-fly conversion and buffering of 8kHz mono PCM to standard `.wav` files.
* **Physical Audio I/O:** Direct reading and writing of audio files (`input.wav`, `output.wav`) for the AI pipeline.

**🖥️ Frontend Architecture**
* **Vanilla JavaScript:** Zero-dependency DOM manipulation, asynchronous Fetch API integration, and session state management.
* **Vanilla CSS3:** Custom responsive styling utilizing CSS variables (`:root`), Flexbox, and custom keyframe animations.
* **Google Fonts:** Typography powered by IBM Plex Sans & IBM Plex Mono.

**🗄️ Environment & Version Control**
* **Virtual Environments (`venv`):** Isolated dependency management for Python AI scripts (`python_scripts/`).
* **NPM (`node_modules`):** Package management for Node.js backend dependencies.
* **Git (`.gitignore`):** Version control configuration to exclude heavy audio files, modules, and virtual environments from the repository.

---

## 🔗 Day 2 Deliverables (Submission Links)
* **📊 Presentation (PPT):** [View Presentation](https://canva.link/zb1jm6lkgr6weyx)
* **🎥 Video Demo:** `[Insert Public Video Demo Link Herehttps://drive.google.com/file/d/1ekeHSliYZKV84E_f1EJKAN4NgiNVJdrF/view?usp=drive_link]`
* **🌐 Live Deployment:** `[Insert Live Deployment Link Here]`
