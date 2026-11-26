# SignalDesk — 7-day build and publishing plan

Assume 60 minutes per day. Goal: a portfolio demo with UI, API, tests, GitHub and hosting.

- Day 1: Run the starter locally. Visit `/`, `/docs`, `/health`. Learn what a GET request does. Change dashboard heading and commit/push to a public GitHub repository. **Done when:** the webpage loads and the first GitHub commit exists.
- Day 2: Use `/docs` to add and list findings. Locate `POST /api/findings`, identify input and output. **Done when:** you can explain data flow: browser -> API -> DB -> response.
- Day 3: Add a severity summary chart or filter improvement via Codex. **Done when:** you test the new behavior yourself.
- Day 4: Improve error handling or build an edit form. Have Codex add a meaningful pytest. **Done when:** `pytest -q` passes and you understand a test.
- Day 5: Polish responsive UI and README, add screenshots. **Done when:** both mobile and desktop work.
- Day 6: Review GitHub commit history, polish README, and verify GitHub Actions CI. **Done when:** the repository has code and tests pass in CI.
- Day 7: Connect GitHub repository in Render and deploy as web service. Verify `/`, `/docs`, `/health`; include live URL in README. **Done when:** public demo works in READ_ONLY_MODE.

## Future improvements (NOT required for the one-week deadline)
- Authentication and authorization for writes
- PostgreSQL managed DB and Alembic migrations
- Pagination, audit history, robust observability
- Docker and production security hardening

## Day 1 Codex task

`Read AGENTS.md and explain the responsibilities of app/main.py, app/database.py, app/models.py, app/templates/index.html and app/static/app.js in plain English. Do not modify any files yet. Then ask me to trace what happens when a user opens / in the browser.`
