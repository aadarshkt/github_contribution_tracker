# GitHub Contribution Tracker

A comprehensive dashboard for tracking and analyzing your contributions to any GitHub repository. Get insights on code quality, contribution patterns, and areas for improvement using AI-powered analysis.

## Features

- **Repository Analysis**: Analyze your contributions to any GitHub repository
- **Quality Scoring**: AI-powered quality assessment of your pull requests (1-10 scale)
- **SWOT Analysis**: Strengths, Weaknesses, Opportunities, and Threats analysis of your contributions
- **Comprehensive Metrics**: Track lines of code, PR lifecycle, merge ratios, and more
- **Issue Interaction Quality**: Assess the quality of your issue discussions and comments
- **Innovative Metrics**: Bus factor contribution, review contribution ratio, code churn rate

## Tech Stack

**Frontend:**

- React.js with TypeScript
- Vite for development and building
- Tailwind CSS for styling
- shadcn/ui components
- React Query for data fetching
- Axios for API calls

**Backend:**

- FastAPI (Python)
- GitHub API integration
- Google Gemini AI for code analysis
- Pydantic for data validation

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 16+
- GitHub account
- Google Gemini API key (optional, for AI analysis)

### Backend Setup

1. Navigate to the backend directory:

   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create environment file:

   ```bash
   cp .env.example .env  # or create .env manually
   ```

5. Edit `.env` file with your API keys:

   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   GITHUB_TOKEN=your_github_token_optional  # For higher rate limits
   BACKEND_PORT=8000
   ALLOWED_ORIGINS=http://localhost:5173
   ```

6. Start the backend server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

### Frontend Setup

1. Navigate to the frontend directory:

   ```bash
   cd frontend
   ```

2. Install dependencies:

   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

### Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Usage

1. **Enter GitHub Username**: Input any GitHub username in the search box
2. **Select Repository**: Choose from the user's public repositories
3. **View Analysis**: Get comprehensive insights including:
   - Code contribution metrics
   - AI-powered quality scores
   - SWOT analysis of contributions
   - Issue interaction quality
   - PR lifecycle analytics

## API Endpoints

- `GET /api/v1/user/{username}/repos` - Get user's repositories
- `GET /api/v1/analysis/{username}/{repo_name}` - Get contribution analysis
- `GET /health` - Health check

## Configuration

### Environment Variables

**Backend (.env):**

- `GEMINI_API_KEY`: Google Gemini API key for AI analysis
- `GITHUB_TOKEN`: GitHub personal access token (optional, increases rate limits)
- `BACKEND_PORT`: Backend server port (default: 8000)
- `ALLOWED_ORIGINS`: CORS allowed origins

**Frontend:**

- `VITE_API_BASE_URL`: Backend API URL (default: http://localhost:8000)

## Metrics Explained

- **Lines Added/Deleted**: Total code changes in your PRs
- **Code Churn Rate**: Ratio of deleted to added lines (lower is better)
- **Merge Rate**: Percentage of PRs that were merged vs closed
- **Review Contribution Ratio**: Reviews you authored vs PRs you created
- **Bus Factor Contribution**: Your relative impact on the codebase
- **PR Size Distribution**: Small (<50 lines), Medium (50-200), Large (>200)
- **Average PR Lifecycle**: Time from PR creation to merge/close

## Limitations

- Analysis is limited to public repositories
- GitHub API rate limits apply (60 requests/hour without token, 5000 with token)
- AI analysis requires a valid Gemini API key
- Real-time analysis only (no database storage)

## Development

### Project Structure

```
github_contribution_tracker/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/v1/         # API routes
│   │   ├── core/           # Configuration
│   │   └── services/       # Business logic
│   └── requirements.txt
└── frontend/               # React frontend
    ├── src/
    │   ├── components/     # UI components
    │   ├── hooks/          # React hooks
    │   ├── types/          # TypeScript types
    │   └── api/            # API integration
    └── package.json
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

If you encounter any issues or have questions, please create an issue on GitHub.
