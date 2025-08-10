#!/bin/bash

echo "🚀 Starting GitHub Contribution Tracker..."

# Kill any existing processes
pkill -f uvicorn 2>/dev/null
pkill -f "vite" 2>/dev/null

# Start backend
echo "📡 Starting backend server..."
cd backend
source .venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 3

# Test backend
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend server is running on http://localhost:8000"
else
    echo "❌ Backend server failed to start"
    exit 1
fi

# Start frontend
echo "🎨 Starting frontend server..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

# Wait a moment for frontend to start
sleep 3

echo "🎉 Both servers are starting up!"
echo ""
echo "📍 Access your app at:"
echo "   Frontend: http://localhost:5173"
echo "   Backend:  http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "⚠️  Remember to configure your .env file in the backend directory:"
echo "   - GEMINI_API_KEY (optional, for AI analysis)"
echo "   - GITHUB_TOKEN (optional, for higher rate limits)"
echo ""
echo "Press Ctrl+C to stop all servers"

# Wait for user to stop
trap 'kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit' INT
wait
