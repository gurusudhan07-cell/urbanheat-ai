# UrbanHeat AI
Urban heat island mapping and tree planting planner for Chennai.

Live link : https://gurusudhan07-cell.github.io/urbanheat-ai/

## Run (Python 3.10+)
Windows: double-click run.bat. Dashboard: http://127.0.0.1:8000/dashboard.html

    python -m venv .venv
    .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    python backend/fetch_real_data.py
    python -m uvicorn main:app --app-dir backend --reload
Open http://127.0.0.1:8000 (API docs at /docs). Tests: `pytest backend`

## Data and limits
- Real: MODIS MOD11A2 land surface temperature and MOD13Q1 NDVI via ORNL DAAC.
- Sample: the grid map, planner and simulator further up the page.
- NDVI is vegetation greenness, not tree canopy. 1 km pixels cannot choose a planting site.
- Score = 60% heat + 40% low NDVI; hotspots are the hottest 15% of cells.

## Accounts and API
Sign up at /login.html. Interactive API list: /docs. Accounts and messages are stored in data/app.db.
Before public hosting add HTTPS with secure cookies and a stronger, persistent login rate limit. No password reset yet.
