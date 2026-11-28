# US Top 50 Playlist Performance & Song Popularity Trend Analysis

Historical analytics for Atlantic Recording Corporation (18 May 2024 – 27 Nov 2025, 555 daily snapshots).

## Setup
1. Install Python 3.10+ from https://www.python.org/downloads/
2. `pip install -r requirements.txt`
3. Keep the CSV at `data/Atlantic_United_States.csv`

## Run
- `python analysis.py`   -> prints EDA results, saves tables/charts to `outputs/`
- `streamlit run app.py` -> opens the dashboard at http://localhost:8501

## Files
- `data_processing.py` – ingestion, validation, feature engineering (days on chart, avg/best rank, volatility, 7-day popularity trend, dominance index)
- `analysis.py` – full EDA, correlations, significance test
- `app.py` – Streamlit dashboard (timeline, song trends, artist leaderboard, popularity vs rank, content panels; date/artist/song/rank/album filters)
- `EXECUTIVE_SUMMARY.md` – stakeholder summary

## Data-cleaning notes
- Dates are dd-mm-yyyy and were parsed explicitly.
- Song title alone is not unique (e.g. "Ghostbusters" by two artists), so song identity = title + artist.
- 48 duplicate song-date rows were removed (kept best rank); 1 date had a double snapshot (100 rows) and was trimmed to 50.
