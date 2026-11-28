# 🎵 US Top 50 Playlist Performance & Song Popularity Trend Analysis

A data science project that analyses 18 months of daily US Top 50 playlist data for **Atlantic Recording Corporation**.
It answers: *how long do songs stay on the chart, how stable are their ranks, which artists dominate, and do song attributes (explicit, single/album, duration, album size) affect success?*

> Scope: **historical analytics only** – no prediction or recommendation models.

---

## 📊 Key Findings

| Area | Result |
|---|---|
| Data | 27,750 clean rows · 555 days (18 May 2024 – 27 Nov 2025) · 977 songs · 244 artists |
| Turnover | ~3.5 new songs enter (and leave) per day; peak entries on Mon/Tue |
| Longevity | Median song stays **7 days**; 54% last ≤ 7 days; 76 songs last 100+ days |
| Peak rank vs longevity | Strong link (Spearman ρ = −0.58): #1 songs average ~127 days, songs never above rank 25 average ~8 days |
| Artist dominance | Top 5 artists hold **26.7%** of all chart slots (Taylor Swift 7.3%, Zach Bryan 6.8%, Morgan Wallen 6.0%) |
| Popularity vs rank | Only moderate correlation (ρ = −0.25) |
| Singles vs albums | Singles average 39.7 days on chart vs 24.9 for album tracks |
| Explicit content | 47.9% of chart slots; small, mixed effect on performance |
| Duration / album size | Weak effects (\|ρ\| < 0.20) |

Full details: [`docs/US_Top50_Research_Paper.docx`](docs/US_Top50_Research_Paper.docx) and [`EXECUTIVE_SUMMARY.md`](EXECUTIVE_SUMMARY.md).

---

## 🗂️ Project Structure

```
us_top50/
├── data/
│   └── Atlantic_United_States.csv     # raw dataset
├── docs/
│   └── US_Top50_Research_Paper.docx   # 15-page research paper
├── outputs/                           # created by analysis.py (CSV tables + HTML charts)
├── data_processing.py                 # ingestion, validation, feature engineering
├── analysis.py                        # EDA, correlations, significance tests
├── app.py                             # Streamlit dashboard
├── requirements.txt
├── EXECUTIVE_SUMMARY.md
└── README.md
```

## 🧰 Tech Stack
Python 3.10+ · pandas · NumPy · SciPy · Plotly · Streamlit

---

## 🚀 Getting Started

### 1. Install Python
Download from https://www.python.org/downloads/ (tick **"Add Python to PATH"** on Windows).
Check: `python --version`

### 2. Open the project folder
```bash
cd us_top50
```

### 3. (Recommended) Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the analysis (optional)
```bash
python analysis.py
```
Prints the results and saves tables and charts into `outputs/`.

### 6. Launch the dashboard
```bash
streamlit run app.py
```
Opens at http://localhost:8501

---

## 🖥️ Dashboard Features

**Sidebar filters:** date range · rank range slider (1–50) · album type · artist · song

| Tab | Contents |
|---|---|
| Timeline | Daily snapshot explorer, entries vs exits, fastest risers and decliners |
| Song trends | Rank trajectories, 7-day popularity trend, longest-running songs, peak rank vs longevity |
| Artists | Dominance leaderboard (top-N), monthly artist presence |
| Popularity vs rank | Scatter plot, correlation, tier box plots, stability vs volatility |
| Content attributes | Explicit vs non-explicit, single vs album, duration and album-size charts |
| Data quality | Validation checks, rows per day, cleaned-data sample |

---

## 🧮 Metrics (KPIs)

| KPI | Definition |
|---|---|
| Days on Chart | Number of distinct days a song appears |
| Average Rank / Best Rank | Mean / minimum position |
| Rank Volatility Index | Standard deviation of a song's daily rank |
| Popularity Trend Score | 7-day rolling average of popularity |
| Artist Dominance Index | Artist's chart slots ÷ all chart slots × 100 |
| Explicit Content Share | Share of chart slots flagged explicit |

## 🧹 Data Cleaning Notes
- Dates are `dd-mm-yyyy` and are parsed explicitly.
- A song is identified by **title + artist** (the same title can belong to different artists).
- 48 duplicate song-date rows were removed (best rank kept); 1 date with a double snapshot (100 rows) was trimmed to 50.
- Primary artist = first credited name; names such as "Tyler, The Creator" are protected from splitting.

## ⚠️ Limitations
- Associations only – no causal claims.
- 50 songs were already on the chart on day 1 and 50 on the last day, so their days on chart are truncated.
- No stream counts, revenue or release dates in the data.
- Popularity is a vendor score; some zero values may be missing data.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'scipy'` (or plotly/streamlit) | Run `pip install -r requirements.txt` in the same Python you use to run the app |
| `FileNotFoundError` for the CSV | Keep the file at `data/Atlantic_United_States.csv` |
| `streamlit` command not found | Use `python -m streamlit run app.py` |
| Charts empty | Widen the date range / rank range in the sidebar |

---

## ☁️ Deploy Online (free)
1. Push this folder to a GitHub repository (include `data/` and `requirements.txt`).
2. Go to https://streamlit.io/cloud, sign in with GitHub and click **New app**.
3. Choose the repo, set the main file to `app.py`, then **Deploy**.

## 📝 Resume Description
> **US Music Chart Analytics Dashboard** – Python, pandas, Plotly, Streamlit
> Cleaned and analysed 27,750 daily chart records; engineered KPIs (chart longevity, rank volatility, artist dominance); found that peak rank is the strongest driver of longevity and that singles outlast album tracks; built an interactive Streamlit dashboard and a 15-page research paper.

## 🔮 Future Work
Release-date data for time-to-peak analysis · survival analysis of chart life · joining stream counts to revenue · multi-country comparison.

## 📄 License / Data
Dataset provided for educational use (Unified Mentor project). Replace with your own licence if you publish the repository.
