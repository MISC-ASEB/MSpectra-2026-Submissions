# Intervyo AI v2.0 - How to Run

Because this is a decoupled frontend and backend, you need to run them on separate terminal processes. Additionally, if you have old processes stuck running on your ports (5000 and 5173), you need to kill them first.

Follow these instructions to safely kill the old processes and start everything fresh.

## 1. Setup Backend
Open a terminal, navigate to the `backend` folder, kill any old processes on port `5000`, and start the server:

```bash
cd backend
lsof -ti:5000 | xargs kill -9 || true
node index.js
```
*Note: Make sure your `backend/.env` file is populated with your `GEMINI_API_KEY` and `SUPABASE_URL`, otherwise the server will throw an API Key warning!*

## 2. Setup Frontend
Open a **new** terminal tab, navigate to the `frontend` folder, install the new dependencies, kill any old processes on port `5173`, and start Vite:

```bash
cd frontend
lsof -ti:5173 | xargs kill -9 || true
npm install
npm run dev
```

---

## Alternative: One-Click Start Script
If you want to boot everything up in one go using a script, you can run the `start-all.sh` script I created in the root directory.

Open your master terminal in the `HAVELOC` folder and run:
```bash
./start-all.sh
```
