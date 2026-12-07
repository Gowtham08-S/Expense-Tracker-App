# Deployment Guide

There are two ways to publish this project. For the capstone **Live Website** deliverable, use **Option A** (fastest, never sleeps).

## Option A: GitHub Pages (recommended, about 2 minutes, free)
The folder `docs/` contains `index.html`: a complete website with an interactive demo, features, architecture and database schema.

1. Push the project to a GitHub repository named **`expense-tracker`** (the links in the project assume this name).
2. On GitHub open the repo -> **Settings** -> **Pages** (left menu).
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
4. Set **Branch** to `main` and the folder to **`/docs`**, then click **Save**.
5. Wait 1-2 minutes and refresh the Pages screen. A green box shows:
   **Your site is live at `https://gowtham08-s.github.io/expense-tracker/`**
6. Open that link and check that the demo works. This is your **Live Website** link.

If the repo has a different name, the site URL is `https://gowtham08-s.github.io/<repo-name>/`. Also update the GitHub links inside `docs/index.html` and `README.md`.

> The Pages site is a static, browser-based version of the app (GitHub Pages cannot run Python). It stores data in the visitor's browser. The complete Python/Flask/SQLite code is in the same repository.

## Option B: Render (runs the real Flask app, about 5 minutes, free)
The repo already contains everything Render needs: `requirements.txt`, `Procfile` and `render.yaml`.

## Steps
1. Push the project to GitHub (see README).
2. Go to **https://render.com** and sign up with your GitHub account.
3. Click **New +** -> **Web Service** and choose your repository.
4. Fill in (Render may auto-detect these from `render.yaml`):
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn "app:create_app()" --bind 0.0.0.0:$PORT`
   - **Instance type:** Free
5. Open **Environment** and add:
   | Key | Value |
   |---|---|
   | `SECRET_KEY` | any long random text (e.g. 40 random characters) |
   | `DEMO_MODE` | `1` (shows the "Reset demo data" button) |
   | `PYTHON_VERSION` | `3.12.3` |
6. Click **Create Web Service** and wait for the build (2-4 minutes).
7. Your live website URL appears at the top, like `https://expense-tracker-xxxx.onrender.com`.
8. Open `/health` on that URL. It should show `{"status":"ok"}`.

## Good to know
- **Free instances sleep** after ~15 minutes without visitors; the first visit afterwards takes about 30-60 seconds to wake up. Open the site once before sharing the link or recording.
- **SQLite on free hosting is temporary.** Data resets when the service restarts or redeploys. That is fine for a demo: the app re-creates the tables and loads sample data automatically, and `DEMO_MODE` adds a button to reset the demo any time.
- For permanent data, use a Render persistent disk or move to PostgreSQL (the SQL is isolated in `repository.py`, so only that file needs to change).
- Never commit real secrets. `SECRET_KEY` belongs in the host's environment settings.

## Alternative: PythonAnywhere (free)
1. Create an account at pythonanywhere.com and open a **Bash console**.
2. `git clone https://github.com/<you>/<repo>.git` then `cd <repo>` and create a virtualenv: `mkvirtualenv --python=python3.12 venv` and `pip install -r requirements.txt`.
3. **Web** tab -> **Add a new web app** -> **Manual configuration** -> Python 3.12.
4. Set **Virtualenv** path, and edit the **WSGI configuration file** to contain:
   ```python
   import sys
   sys.path.insert(0, "/home/<username>/<repo>")
   from app import create_app
   application = create_app()
   ```
5. Add environment variable `SECRET_KEY` in the WSGI file (`import os; os.environ["SECRET_KEY"] = "..."` above the import), then click **Reload**.
