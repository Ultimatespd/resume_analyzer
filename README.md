# resume_analyzer
Analyze a resume against a job description and suggest changes.

FastAPI backend, React (Vite) frontend, Gemini API for analysis.

## Setup

Requires Python 3.11+ and Node 20.19+ (or 22.12+).

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env          # then set GEMINI_API_KEY in .env
uvicorn main:app --reload
```

Runs on http://localhost:8000 (API docs at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173, choose a `.pdf` or `.md` resume, paste a job description
and click **Analyze resume**. **Ping Gemini** checks the connection on its own.

Every analysis is saved, including the resume and job description text, to
`resume_analyzer.db` in the project root. The backend creates this file on first run.
Delete it while the backend is stopped to clear your past analyses.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```
