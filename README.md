# SignalDesk

A beginner-friendly full-stack **security findings tracker** built with **FastAPI**, **SQLAlchemy**, **SQLite**, **Jinja2**, plain CSS and JavaScript. Includes a web dashboard, documented REST API, API tests, GitHub Actions and Render deployment configuration.

> **Learning/portfolio project, not a production security platform.** Seed data is fictional. Public deployment defaults to read-only so strangers cannot create, modify, or delete records.

## Features
- Dashboard metrics and sample security findings
- Search by title/source; filter by severity and status
- Local CRUD: create finding, list findings, change status, delete finding
- Interactive API documentation at `/docs`
- `/health` for deploy checks; automated pytest tests
- One backend serving both API and UI — no frontend build tools

## Run locally (Windows PowerShell)

```powershell
# Open PowerShell in the folder that contains requirements-dev.txt
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```

If PowerShell blocks activating virtual environments, use `cmd.exe` and `.venv\Scripts\activate.bat`, or call `.venv\Scripts\python.exe` directly instead of activating it. If `py -3` is unavailable, use `python -m venv .venv`.

## Run locally (macOS / Linux)

```bash
# Open a terminal in the folder that contains requirements-dev.txt
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```

Go to **http://127.0.0.1:8000** for the UI, **http://127.0.0.1:8000/docs** for API docs, and **http://127.0.0.1:8000/health** for the health endpoint. Stop using Ctrl+C.

## Run the tests

```bash
python -m pytest -q
```

## Push to GitHub (public repository)

1. Sign in to https://github.com and create a **New repository**. Name it `signaldesk`, choose **Public**, and do not initialize with a README, license or `.gitignore` (those files already exist locally).
2. From the unpacked project folder, run:

```bash
git init
git add .
git commit -m "chore: initialize SignalDesk project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/signaldesk.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username. GitHub may open a browser-based sign-in via Git Credential Manager. Do not put access tokens or passwords in source files, commit messages or chat messages.

## Deploy to Render from GitHub

1. Visit https://dashboard.render.com and create a **New → Web Service**.
2. Connect your **GitHub** repository and select `signaldesk`.
3. Choose **Python** runtime and a suitable plan (Free, if available to your account).
4. **Build command:** `pip install -r requirements.txt`
5. **Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Set environment variable `READ_ONLY_MODE=true` (important for public demos). `/health` is the health-check path.
7. Deploy. Then test the dashboard and `/docs` using the public URL.

**Data limitation:** Render's Free web services have an ephemeral filesystem and may spin down when idle. The local SQLite database and changes are not durable on this hosting tier. Public read-only demo mode exists to avoid storing edits there. A later upgrade can use persistent PostgreSQL plus authenticated writes.

## Commit after each meaningful change

From the project folder, use:

```bash
git status
git diff
git add .
git commit -m "feat: improve findings dashboard"
git push
```

Change the commit message to match your work; do not create empty commits just to maintain a streak. Never check in `.env`, `.venv`, real security findings, API keys, or generated SQLite databases. Every push to `main` triggers tests via `.github/workflows/tests.yml` (check the **Actions** tab in GitHub).

## Codex IDE extension

Open this folder in the IDE, open the Codex panel, and ask it to read `AGENTS.md`. You do **not** need the Codex CLI for these steps. Review changed files and run tests before committing.

## Basic API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Web dashboard |
| GET | `/health` | Health status |
| GET | `/api/findings` | List/filter findings |
| POST | `/api/findings` | Create a finding (local mode) |
| PATCH | `/api/findings/{id}` | Change status (local mode) |
| DELETE | `/api/findings/{id}` | Delete finding (local mode) |
| GET | `/api/stats` | Summary metrics |

## Where things live

- `app/main.py`: HTTP routes (what requests the backend handles)
- `app/models.py`: Database table fields
- `app/database.py`: Database connection and sessions
- `app/templates/index.html`: Webpage structure
- `app/static/styles.css`: Layout, colors and responsive design
- `app/static/app.js`: Browser requests to backend APIs
- `tests/test_api.py`: Automatic API behavior checks
- `AGENTS.md`: Ground rules for Codex
- `docs/7_DAY_PLAN.md`: Daily plan and first prompt

## Security considerations

This is a portfolio demo without user accounts, authentication, authorization, rate limiting, migrations or complete audit logging. Do **not** deploy it with public writes enabled or use it to store real company security data. Learn each feature, review Codex output, and run tests before committing.


## Publishing note

Publish only this learning project with fictional seed data. Do not copy proprietary source code, screenshots, service configurations or security findings from an employer.
