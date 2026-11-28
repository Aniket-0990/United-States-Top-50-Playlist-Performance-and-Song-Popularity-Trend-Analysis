"""Runs the full EDA and saves charts + tables to outputs/."""
import plotly.express as px
import pandas as pd
import os
from data_processing import load_and_clean, song_features, artist_features, entry_exit

df, rep = load_and_clean()
songs, artists, ee = song_features(df), artist_features(df), entry_exit(df)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs") + os.sep
os.makedirs(out, exist_ok=True)
songs.to_csv(out + "song_features.csv", index=False)
artists.to_csv(out + "artist_features.csv", index=False)
res = {}

try:
    from scipy import stats
except ImportError:
    stats = None
    print("NOTE: scipy not installed -> using pandas for correlations, skipping significance test "
          "(pip install scipy to enable it).")


def spearman(x, y):
    if stats is not None:
        return stats.spearmanr(x, y)[0]
    return pd.Series(x).rank().reset_index(drop=True).corr(pd.Series(y).rank().reset_index(drop=True))


# ---- Validation
print("VALIDATION", rep)

# ---- Playlist dynamics
res["avg_daily_entries"] = ee["entries"].mean()
fast = df.dropna(subset=["rank_change"]).nlargest(10, "rank_change")[["date", "song", "artist", "prev_position", "position", "rank_change"]]
slow = df.dropna(subset=["rank_change"]).nsmallest(10, "rank_change")[["date", "song", "artist", "prev_position", "position", "rank_change"]]
fast.to_csv(out + "fast_risers.csv", index=False); slow.to_csv(out + "fast_fallers.csv", index=False)

# ---- Song level
res["median_days"] = songs["days_on_chart"].median()
res["one_week_or_less_pct"] = (songs["days_on_chart"] <= 7).mean() * 100
res["longest"] = songs.nlargest(10, "days_on_chart")[["song", "artist", "days_on_chart", "avg_rank", "best_rank"]]
res["peak_vs_longevity_corr"] = songs[["best_rank", "days_on_chart"]].corr(method="spearman").iloc[0, 1]

# ---- Popularity vs rank
res["pop_rank_corr"] = spearman(df["position"], df["popularity"])
res["pop_by_tier"] = df.groupby("tier", observed=True)["popularity"].agg(["mean", "median", "std"])

# ---- Content attributes
res["explicit_share"] = df["is_explicit"].mean() * 100
res["explicit_perf"] = songs.groupby("is_explicit")[["avg_rank", "avg_popularity", "days_on_chart"]].mean()
res["album_perf"] = songs.groupby("album_type")[["avg_rank", "avg_popularity", "days_on_chart"]].agg("mean").assign(n=songs.groupby("album_type").size())
res["dur_corr_rank"] = spearman(songs["duration_min"], songs["avg_rank"])
res["dur_corr_pop"] = spearman(songs["duration_min"], songs["avg_popularity"])
res["tracks_corr_rank"] = spearman(songs["total_tracks"], songs["avg_rank"])
# significance test: explicit vs clean avg rank
a, b = songs[songs.is_explicit]["avg_rank"], songs[~songs.is_explicit]["avg_rank"]
if stats is not None:
    res["explicit_mannwhitney_p"] = stats.mannwhitneyu(a, b)[1]

for k, v in res.items():
    print(f"\n== {k}\n{v}")
print("\nTOP ARTISTS\n", artists.head(10))

# ---- Charts (saved as HTML)
px.histogram(songs, x="days_on_chart", nbins=60, title="Distribution of Days on Chart").write_html(out + "days_on_chart.html")
px.scatter(songs, x="days_on_chart", y="best_rank", hover_data=["song", "artist"], title="Peak Rank vs Longevity").update_yaxes(autorange="reversed").write_html(out + "peak_vs_longevity.html")
px.bar(artists.head(15).iloc[::-1], x="total_appearances", y="primary_artist", orientation="h", title="Artist Dominance").write_html(out + "artist_dominance.html")
px.box(df, x="tier", y="popularity", title="Popularity by Chart Tier").write_html(out + "popularity_tiers.html")
px.line(ee, x="date", y=["entries", "exits"], title="Daily Entries & Exits").write_html(out + "entries_exits.html")
print("\nSaved outputs to", out)
