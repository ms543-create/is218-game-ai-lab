# Ghosts in the Gym · IS218 Game AI Lab

A basketball puzzle with accounts, a server-calculated result, private history, and saved replays.

[Research site and project record](https://ms543-create.github.io/is218-game-ai-lab/project-record.html)

[Improve and Hand Off](https://ms543-create.github.io/is218-game-ai-lab/project-record.html#improve-and-hand-off)

## Run the basketball app

Use Python 3.14. From the repository folder on Windows, run the following commands.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m flask --app gym run --host 127.0.0.1 --port 4190
```

On macOS/Linux, use `.venv/bin/python` in place of `.venv/Scripts/python.exe`.
Open http://127.0.0.1:4190 on the computer running the server. Register a synthetic account with a password of at least 12 characters. Start a play and record five moves. Right/up/right/up/wait with a pass on beat five scores two. Sign out and sign back in to open the saved replay from history.

SQLite data and the generated signing key live in the ignored `instance/` directory. Keep that directory across restarts. Sessions expire after 30 minutes. Password changes sign out every session for that account. This is a local classroom app; public backend deployment is pending.

## Verify

```powershell
.venv/Scripts/python.exe -m pytest -q tests
.venv/Scripts/python.exe -m experiments.compare_rules
```

December 6, 2026 local result: 16 tests passed. Pattern experiment: 15,625 pairs, 3,745 legal, 30 scoring, zero differences. See the project record for evidence and pending human checks.

## Research site

Run `npm ci` and `npm run docs:dev` for the VitePress site. `npm run docs:build` checks the production build. GitHub Actions publishes documentation on pushes to main and runs the Python tests separately.
