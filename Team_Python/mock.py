import os
import json
import re
import uuid
from gtts import gTTS
from playsound import playsound
import speech_recognition as sr
from groq import Groq
import whisper
import sounddevice as sd
from scipy.io.wavfile import write
import tempfile

# Load model once
model = whisper.load_model("small")  # you can use "small" for better accuracy
# ==============================
# 🔑 API SETUP
# ==============================
api_key = os.getenv("GROQ_API_KEY1")

if not api_key:
    raise ValueError("❌ Please set GROQ_API_KEY environment variable")

client = Groq(api_key=api_key)

# ==============================
# 🔊 TEXT TO SPEECH (gTTS)
# ==============================
def speak(text):
    print(f"\n🤖 AI: {text}")

    try:
        filename = f"voice_{uuid.uuid4()}.mp3"

        tts = gTTS(text=text, lang='en')
        tts.save(filename)

        playsound(filename)

        os.remove(filename)

    except Exception as e:
        print("TTS ERROR:", e)


# ==============================
# 🎤 SPEECH TO TEXT
# ==============================

def listen(duration=8, fs=16000):
    try:
        print("🎤 Listening (Whisper)...")

        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
        sd.wait()

        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        write(temp_file.name, fs, recording)

        print("⏳ Transcribing...")

        result = model.transcribe(temp_file.name,language="en",fp16=False)

        text = result["text"].strip()

        print(f"🗣 You (Whisper): {text}")

        return text

    except Exception as e:
        print("❌ Whisper Error:", e)
        return None

# ==============================
# 🔄 API CALL
# ==============================
def safe_generate(prompt, temperature=0.3):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a realistic and fair technical interviewer. Do not interrupt. Wait for complete answers. Do not ask coding questions.. Return only required output. Never answer as candidate."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=temperature
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        print("❌ API ERROR:", e)
        return None


# ==============================
# 🧾 JSON PARSER
# ==============================
def parse_json(text):
    if not text:
        return None

    try:
        return json.loads(text)
    except:
        try:
            match = re.search(r'\{.*\}|\[.*\]', text, re.DOTALL)
            if match:
                return json.loads(match.group())
        except:
            pass

    print("⚠️ JSON parsing failed:", text)
    return None


# ==============================
# 🧠 HELPERS
# ==============================
def normalize(skill):
    return skill.strip().lower()

def red_flag(ans):
    return any(x in ans.lower() for x in ["idk", "don't know", "dont know", "no idea"])


# ==============================
# 🎯 AI FUNCTIONS
# ==============================
def get_questions(jd):
    prompt = f"""
Generate 5 interview questions.

Return JSON:
[{{"question":"...","skill":"..."}}]

JD:
{jd}
"""
    return parse_json(safe_generate(prompt))


def evaluate(q, a):
    prompt = f"""
Evaluate strictly.

Rules:
0-2: no understanding
3-5: partial
6-7: good
8-10: strong

Return JSON:
{{"score":0-10,"weaknesses":["..."]}}

Q: {q}
A: {a}
"""
    return parse_json(safe_generate(prompt, 0.2))


def followup(q, a, w):
    prompt = f"""
Ask a follow-up question based on weaknesses: {w}

Previous Question: {q}
Answer: {a}
"""
    return safe_generate(prompt)


# ==============================
# 🏗️ MAIN LOOP
# ==============================
def run():
    jd = input("📄 Enter Job Description:\n")

    questions = get_questions(jd)

    if not questions:
        print("❌ Failed to generate questions.")
        return

    scores = {}

    for i, qd in enumerate(questions, 1):
        q = qd["question"]
        skill = normalize(qd["skill"])
        scores.setdefault(skill, [])

        followups = 0

        while True:
            speak(q)

            # 🎤 Try voice
            answer = listen()

            # ⌨️ fallback
            if not answer:
                answer = input("⌨️ Type your answer: ").strip()
                
            print(f"\n🧾 Interpreted: {answer}")
            confirm = input("Correct? (y/n): ")
            if confirm.lower() == "n":
                answer = input("Type answer: ")    
            # 🚪 Exit option
            if answer.lower() in ["exit", "quit", "stop"]:
                speak("Ending interview. Goodbye.")
                return

            print("DEBUG:", answer)

            if not answer or len(answer) < 3:
                speak("Invalid response. Skipping.")
                scores[skill].append(0)
                break
            if len(answer.split()) < 5:
                speak("Please give a more complete answer.")
                continue

            if red_flag(answer):
                speak("That indicates lack of knowledge.")
                scores[skill].append(0)
                break

            ev = evaluate(q, answer)

            if not ev:
                speak("Evaluation failed. Moving on.")
                break

            score = ev["score"]
            scores[skill].append(score)

            speak(f"Your answer scores {score} out of 10.")

            if score >= 8:
                speak("Good answer. Moving forward.")
                break

            if followups >= 2:
                speak("Next question.")
                break

            q = followup(q, answer, ev.get("weaknesses", []))
            followups += 1

    # ==============================
    # 📊 FINAL RESULT
    # ==============================
    all_scores = [s for v in scores.values() for s in v]
    avg = sum(all_scores) / len(all_scores) if all_scores else 0

    if avg < 4:
        verdict = "Reject"
    elif avg < 7:
        verdict = "Consider"
    else:
        verdict = "Strong Hire"

    speak(f"Interview complete. Final verdict is {verdict}.")
    print("\n📊 Scores:", scores)


if __name__ == "__main__":
    run()
