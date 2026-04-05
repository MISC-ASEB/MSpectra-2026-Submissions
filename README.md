# AI-Powered Adaptive Interviewer (ATS Extension)
## Overview

This project is an **AI-powered interview system** designed as an **intelligent extension to Applicant Tracking Systems (ATS)**.

Instead of relying on static screening methods like resumes or MCQ tests, our system conducts **real-time, adaptive interviews** that dynamically evaluate a candidate’s knowledge, reasoning ability, and depth of understanding.

---

## 🎯 Problem Statement

Traditional hiring systems using ATS or only manually suffer from:

* Resume-based filtering done by ATS does not reflect real skills or the depth of those aforementioned skills, leaving companies unable to make sure they   are getting the best of the applicants
* Poor candidate experience as they feel they aren't able to communicate their skills well enough in resume
* Expensive if they wish to interview each candidate in terms of human labour, money and time 

---

## Our Solution

We built an **AI interviewer that behaves like a human interviewer**:

* Asks questions based on job requirements
* Evaluates responses in real-time
* Detects weaknesses
* Dynamically generates follow-up questions
* Provides structured scoring

This transforms hiring from **static screening → intelligent evaluation**

---

## Key Features

### Adaptive Interview Engine

* AI generates questions dynamically
* Follow-up questions based on weak answers
* Probes deeper into candidate knowledge to gauge depth of the underlying concepts

---

### 🎤 Voice-Based Interaction

* Speech-to-Text for answering
* Text-to-Speech for AI questions
* Creates a natural interview experience

---

### Panic Detection & Humanization

* Detects hesitation or uncertainty in responses
* Provides supportive prompts like a real interviewer
* Enables us to reach as close as possible to a real interview experience

---

### 👁️ Proctoring System

* Detects tab switching
* Ensures interview integrity

---

### Real-Time Evaluation

* Scores answers instantly
* Identifies weaknesses
* Tracks candidate performance

---

### Automated Communication

* Recruiters can contact candidates directly
* Email integration via backend

---

## Unique Value Proposition

> This is not just a chatbot or test system.

We built an **adaptive AI interview layer** that can integrate with ATS platforms to evaluate candidates through **dynamic, real-time conversations**.

---

## Tech Stack

### Frontend

* HTML, CSS, Vanilla JavaScript
* Web Speech API (Speech Recognition & TTS)
* IndexedDB (client-side storage)

---

### Backend

* Python (Flask)
* REST API architecture
* Modular routes (Blueprints)

---

### AI Engine

* Groq API (LLaMA 3 model)
* Prompt-based evaluation and question generation

---

### Deployment

* Backend: Render
* Frontend: Vercel

---

### Communication

* JSON-based API calls

---

### Email System
* SMTP (Gmail integration)
---

## System Workflow

1. Candidate applies for a job
2. AI generates interview questions
3. Candidate answers (voice or text)
4. AI evaluates response
5. Weak answer → follow-up question
6. Strong answer → next question
7. Final score generated
8. The recruiter can contact the candidate

---

## 🧪 Example Flow

```
AI: What is Python used for?
Candidate: Basic answer

AI: Can you explain how Python handles memory management?
```

The system adapts based on response quality.

---

## Data Storage

We used **IndexedDB** for:
* User data
* Job listings
* Applications
* Interview results
### Why?
* No backend database required
* Faster development
* Best suited for prototype/demo wherein there is few users and the users shouldnt be able to see each other's information

---

## ⚠️ Limitations

* Data is stored locally (not shared across devices)
* Depends on browser support for speech APIs
* Not yet optimized for large-scale production use

---

## 🚀 Future Improvements

* Cloud database integration (PostgreSQL / Firebase)
* User authentication system
* Multi-user support
* Analytics dashboard for recruiters
* Improved AI evaluation models

---

## Conclusion

This project demonstrates how AI can transform hiring by:

* Moving beyond resumes
* Evaluating real understanding
* Creating a human-like interview experience

It bridges the gap between **automation and real human assessment**.

---

## Team

Team Pythor
Harinandan Praveen
Sai Ram
Arvinth K Balaji 
Aditya Babu

MSpectra 2026 Submission

---

## Presentation: 
https://docs.google.com/presentation/d/1lPMeQ3jTC_5psz462a1ZjPwJ7DnhwWBQCAI95zaOBdE/edit?usp=sharing
## Video demo:
https://drive.google.com/file/d/1hqda0uE72p3iggmZIRGdKBaY-o1WJzlS/view?usp=sharing
