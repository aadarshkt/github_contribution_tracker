# Quick Setup Guide

## 🚀 Quick Start

1. **Run the startup script:**

   ```bash
   ./start_servers.sh
   ```

2. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## ⚙️ Configuration (Optional)

To enable AI analysis and higher GitHub API rate limits:

1. **Edit `backend/.env`:**

   ```bash
   cd backend
   nano .env  # or use your preferred editor
   ```

2. **Add your API keys:**
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   GITHUB_TOKEN=your_github_token_here
   ```

## 📝 Manual Setup (Alternative)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## 🔧 Troubleshooting

### Backend Issues

- **Module not found**: Make sure you're in the `backend` directory when running uvicorn
- **Python version**: Requires Python 3.8+ (tested with 3.9)
- **Port in use**: Kill existing processes: `pkill -f uvicorn`

### Frontend Issues

- **Dependencies**: Run `npm install` in the frontend directory
- **Port in use**: Kill existing processes: `pkill -f vite`

### API Keys

- **Without GEMINI_API_KEY**: App works but uses heuristic analysis instead of AI
- **Without GITHUB_TOKEN**: Limited to 60 requests/hour instead of 5000/hour

## 🎯 Usage

1. Enter any GitHub username
2. Select from their public repositories
3. View comprehensive contribution analysis

## 🛠️ Development

- **Backend**: FastAPI with auto-reload enabled
- **Frontend**: Vite with hot module replacement
- **API Docs**: Available at http://localhost:8000/docs

## 📊 Features

- ✅ Repository analysis
- ✅ AI-powered code quality scoring
- ✅ SWOT analysis of contributions
- ✅ Issue interaction quality assessment
- ✅ Comprehensive metrics dashboard
- ✅ Real-time analysis (no database required)
