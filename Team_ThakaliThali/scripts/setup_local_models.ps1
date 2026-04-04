Write-Host "Activating recommended local-model setup for the voice agent..."

if (-not (Test-Path ".venv")) {
    py -3 -m venv .venv
}

. .\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
pip install torch transformers accelerate
pip install faster-whisper

Write-Host "Optional Indic Parler install:"
Write-Host "pip install git+https://github.com/huggingface/parler-tts.git soundfile"

Write-Host ""
Write-Host "Suggested environment variables:"
Write-Host '$env:PYTHONPATH="src"'
Write-Host '$env:VOICE_AGENT_STT_MODE="whisper"'
Write-Host '$env:VOICE_AGENT_NLU_MODE="qwen"'
Write-Host '$env:VOICE_AGENT_TTS_MODE="indic_parler"'
Write-Host ""
Write-Host "Then run:"
Write-Host 'py -3 -m uvicorn voice_agent.api:app --reload --host 0.0.0.0 --port 8000'
