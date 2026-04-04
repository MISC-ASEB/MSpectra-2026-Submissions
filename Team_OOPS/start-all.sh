#!/bin/bash

echo "🚀 Starting Intervyo AI v2.0 Toolkit..."

echo "🛑 Cleaning up old processes holding ports 5000 and 5173..."
lsof -ti:5000 | xargs kill -9 2>/dev/null || true
lsof -ti:5173 | xargs kill -9 2>/dev/null || true

echo "======================================"
echo "⚡ Starting node backend..."
cd backend
node index.js &
BACKEND_PID=$!
cd ..

echo "======================================"
echo "📦 Installing Frontend Dependencies (if any)..."
cd frontend
npm install

echo "💻 Starting React (Vite) frontend..."
npm run dev &
FRONTEND_PID=$!
cd ..

echo "======================================"
echo "✅ Everything is running successfully!"
echo "Backend logging to port 5000"
echo "Frontend available at http://localhost:5173"
echo "Press [CTRL+C] to stop both servers."

# Wait for process to exit
wait $FRONTEND_PID
wait $BACKEND_PID
