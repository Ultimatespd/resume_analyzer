# Resume Analyzer

**See how well your resume fits a job before you apply, and what to change if it doesn't.**

Give it your resume and a job description. It measures the fit out of 100, explains
the score, and suggests specific edits. It runs on your own computer and keeps every
result, so you can compare one version of your resume with the next.

![An analysis scoring 72 out of 100, shown as a tape measure above grouped recommendations](docs/screenshot.png)

<sub>Shown with sample data.</sub>

## What you get

- **A score you can read at a glance.** A tape measure pulls out to your score. The
  bare marks after it are the gap to 100.
- **The reason behind it.** Two or three sentences on what matched and what didn't.
- **Three to eight suggestions, grouped by type:**

  | Group | What it tells you |
  |---|---|
  | Missing keywords | Terms in the job description that your resume lacks |
  | Skill gaps | Requirements your resume doesn't show |
  | Phrasing | Wording that could be stronger |
  | Formatting | Structure and layout fixes |

- **A history of past analyses.** Reopen any of them without another call to Gemini.

The prompt tells the model never to suggest claiming skills or experience you don't
have. It is still an AI's opinion, so check each suggestion before you use it. The
score is a guide, not a prediction of whether you'll get an interview.

## Quick start

You need Python 3.11+, Node 20.19+ (or 22.12+), and a
[Gemini API key](https://aistudio.google.com/apikey).

### 1. Start the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env          # then set GEMINI_API_KEY in .env
uvicorn main:app --reload
```

It runs on http://localhost:8000. On Windows, once this setup is done, you can
double-click `start-backend.bat` to start it.

### 2. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

### 3. Measure a resume

Open http://localhost:5173, add a `.pdf` or `.md` resume, paste the job description
and click **Analyze resume**.

If something seems wrong, **Ping Gemini** at the bottom of the page tests the
connection on its own.

## How it works

```mermaid
flowchart LR
    UI[React page] -->|resume + job description| API[FastAPI backend]
    API --> Parser[Extract resume text]
    Parser --> Gemini[Gemini API]
    Gemini -->|score, summary, recommendations| Check[Validate the result]
    Check --> DB[(SQLite)]
    Check --> UI
    DB -->|past analyses| UI
```

1. The backend checks the file and extracts its text.
2. It sends that text and the job description to Gemini, along with the JSON
   structure the answer must follow.
3. It validates the answer. An invalid one becomes a clear error, not a made-up score.
4. It saves the result and returns it to the page.

| Layer | Built with |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI, Pydantic |
| Database | SQLite |
| AI | Gemini, through the `google-genai` SDK |
| PDF text | `pypdf` |

## Your data

- **Sent to Google:** the text of your resume and the job description go to the Gemini
  API for each analysis. Remove anything you don't want to share first.
- **Kept on your computer:** the file name, both texts and the result are saved in
  `resume_analyzer.db` in the project root. Git ignores this file.
- **To clear your history:** stop the backend and delete `resume_analyzer.db`. A new
  one is created the next time it starts.

## Limits

- Resumes can be up to 5 MB and 50,000 characters of text.
- Job descriptions can be up to 50,000 characters.
- Scanned or image-only PDFs won't work, because they contain no text to read.

## Settings

Set these in `backend/.env`, then restart the backend.

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Yes | Your Gemini API key |
| `GEMINI_MODEL` | No | The model to use. Default: `gemini-3.5-flash-lite` |

## API

Try the endpoints at http://localhost:8000/docs while the backend is running.

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/analyze` | Analyze a resume. Takes form data: `resume` (file) and `job_description` (text) |
| `GET` | `/api/analyses` | List past analyses, newest first |
| `GET` | `/api/analyses/{id}` | Get one past analysis |
| `GET` | `/api/ping-gemini` | Check the Gemini connection |

## Troubleshooting

| Message or symptom | What to do |
|---|---|
| "Could not reach the backend" | Start the backend and check that it is on port 8000 |
| "GEMINI_API_KEY is not set" | Add your key to `backend/.env` and restart the backend |
| "Gemini is busy right now" | Wait a minute and try again |
| "No text found in the resume" | Export a text-based PDF, or use a Markdown file |
| The frontend won't start because port 5173 is in use | Stop whatever is using it. The backend only accepts requests from that port |

## Development

```
backend/
  main.py          App setup and CORS
  database.py      SQLite schema and queries
  models.py        Request and response shapes
  routes/          API endpoints
  services/        Gemini calls and file parsing
  tests/
frontend/src/
  api/             Calls to the backend
  components/      Form, score tape, recommendations, history
  pages/           The main page
```

Run the backend tests:

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Project conventions are in [AGENTS.md](AGENTS.md).
