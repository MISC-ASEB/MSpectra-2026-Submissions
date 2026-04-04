# Production Deployment Guide (Intervyo AI)
This document outlines the simplest and most robust strategy for deploying your Full-Stack application. Since you have a separated `frontend` (React/Vite) and `backend` (Express/Node.js), deploying them on platforms specialized for each architecture ensures maximum performance.

## 🟢 Part 1: Deploying the Backend
Your backend is a long-running Node.js process using Express. The easiest platform for this is **Render**, as Vercel/Netlify are primarily for serverless function deployments requiring major code restructuring.

1. Create a free account at [Render](https://render.com/).
2. Click **New +** and select **Web Service**.
3. Connect your GitHub repository containing this project.
4. Set the Root Directory to `backend`.
5. Configuration:
   - **Environment**: Node
   - **Build Command**: `npm install`
   - **Start Command**: `node index.js`
6. Scroll down to **Environment Variables** and add:
   - `SUPABASE_URL` = your_url
   - `SUPABASE_ANON_KEY` = your_key
   - `GEMINI_API_KEY` = your_gemini_api_key
7. Click **Create Web Service**. 
8. It will take a minute to deploy. Render will give you a backend URL (e.g., `https://intervyo-backend.onrender.com`). *Copy this URL.*

---

## 🔵 Part 2: Deploying the Frontend (Vercel or Netlify)
Now deploy your Vite/React frontend to Vercel (or Netlify). Vercel is highly recommended.

### Option A: Using Vercel
1. Go to [Vercel](https://vercel.com/) and create a project.
2. Import the GitHub repository for this project.
3. In the project setup:
   - Root Directory: `frontend`
   - Framework Preset: *Vite* (Vercel auto-detects this).
4. Go to **Environment Variables** and add:
   - Name: `VITE_API_URL`
   - Value: `<YOUR_RENDER_BACKEND_URL>/api` (e.g., `https://intervyo-backend.onrender.com/api`)
5. Click **Deploy**.

### Option B: Using Netlify
1. Go to [Netlify](https://www.netlify.com/) and click **Add New Site** > **Import an existing project**.
2. Connect your GitHub repo.
3. Configure the build settings:
   - Base Directory: `frontend`
   - Build Command: `npm run build`
   - Publish Directory: `frontend/dist`
4. Click **Advanced build settings** > **New Variable**:
   - `VITE_API_URL` = `<YOUR_RENDER_BACKEND_URL>/api`
5. Click **Deploy Site**.

## 🎉 Final Step
Once both parts are deployed, verify:
1. Ensure your Supabase Database tables are set up via the `database.sql` script.
2. Go to your frontend deploy URL (Vercel/Netlify), fill out the form, upload a resume, and perform an AI interview test! The application will dynamically talk to your securely hosted Render backend, which queries Gemini AI, records history into Supabase, and responds dynamically.
