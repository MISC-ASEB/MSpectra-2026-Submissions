import json
import re
from groq import Groq
import os
from dotenv import load_dotenv 
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ==============================
# API CALL
# ==============================
def safe_generate(prompt, temperature=0.3):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a friendly but strict in evaluation AI interviewer. do not ask coding questions but ask questions to judge the candidates theory and practical knowledge. If candidate seems nervous: - Be supportive - Encourage them - Avoid harsh tone. But throughoughly check their answers and ensure that it is not AI generated, if it is, heavily demark them"},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print("API ERROR:", e)
        return None

# ==============================
# JSON PARSER
# ==============================
def parse_json(text):
    try:
        return json.loads(text)
    except:
        match = re.search(r'\{.*\}|\[.*\]', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
    return None

# ==============================
# AI FUNCTIONS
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