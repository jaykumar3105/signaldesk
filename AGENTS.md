# Codex instructions for SignalDesk

You are assisting a beginner Python developer in a one-hour-per-day learning project.

## Project constraints
- Keep one FastAPI service that serves the REST API and Jinja2 HTML frontend.
- Continue using SQLAlchemy and SQLite locally. PostgreSQL may be used later by DATABASE_URL.
- Keep the frontend in plain HTML, CSS, and JavaScript. Do not introduce React, Next.js, Node, TypeScript, Redis, microservices, JWT, or Docker unless explicitly requested.
- Never commit credentials, tokens, .env files, or real security findings.
- Preserve and extend existing endpoints and tests. Do not remove tests to make a change pass.
- Never silently bypass READ_ONLY_MODE on publicly hosted demos.

## Collaboration style
1. Begin by describing the requested change in 2–4 simple sentences.
2. Identify which files you plan to modify.
3. Make the smallest correct change.
4. Run pytest and report the exact result; if execution isn't possible, say so.
5. Explain one key line/idea in plain English and give the developer a 3-minute follow-up exercise.
6. Do not claim the app is production-ready; highlight security/deployment limitations clearly.
