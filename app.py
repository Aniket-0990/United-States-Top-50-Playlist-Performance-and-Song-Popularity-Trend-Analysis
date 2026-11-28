"""Streamlit dashboard — US Top 50 Playlist Performance & Song Popularity Trends."""
import streamlit as st
import pandas as pd
import plotly.express as px
from data_processing import load_and_clean, song_features, artist_features, entry_exit

st.set_page_config(page_title="US Top 50 Analytics", page_icon="🎵", layout="wide")


@st.cache_data
def get_data():
    df, rep = load_and_clean()
    return df, rep


df_all, report = get_data()

# ------------------------------------------------------------- Sidebar filters
st.sidebar.header("Filters")
dmin, dmax = df_all["date"].min().date(), df_all["date"].max().date()
date_range = st.sidebar.date_input("Date range", (dmin, dmax), min_value=dmin, max_value=dmax)
rank_range = st.sidebar.slider("Rank range", 1, 50, (1, 50))
album_types = st.sidebar.multiselect("Album type", sorted(df_all["album_type"].unique()),
                                     default=sorted(df_all["album_type"].unique()))
artist_sel = st.sidebar.multiselect("Artist", sorted(df_all["primary_artist"].unique()))
song_sel = st.sidebar.multiselect("Song", sorted(df_all["song_id"].unique()))

if len(date_range) != 2:
    st.info("Select a start and end date.")
    st.stop()

df = df_all[(df_all["date"].dt.date.between(*date_range))
            & df_all["position"].between(*rank_range)
            & df_all["album_type"].isin(album_types)]
if artist_sel:
    df = df[df["primary_artist"].isin(artist_sel)]
if song_sel:
    df = df[df["song_id"].isin(song_sel)]
if df.empty:
    st.warning("No data for the selected filters.")
    st.stop()

songs, artists = song_features(df), artist_features(df)

# ------------------------------------------------------------------- Header/KPIs
st.title("🎵 US Top 50 Playlist Performance & Song Popularity Trends")
st.caption("Atlantic Recording Corporation · historical playlist analytics")
c = st.columns(6)
c[0].metric("Unique songs", f"{songs.shape[0]:,}")
c[1].metric("Avg days on chart", f"{songs['days_on_chart'].mean():.1f}")
c[2].metric("Avg rank", f"{df['position'].mean():.1f}")
c[3].metric("Avg rank volatility", f"{songs['rank_volatility'].mean():.1f}")
c[4].metric("Avg popularity", f"{df['popularity'].mean():.1f}")
c[5].metric("Explicit share", f"{df['is_explicit'].mean()*100:.1f}%")

tabs = st.tabs(["Timeline", "Song trends", "Artists", "Popularity vs rank",
                "Content attributes", "Data quality"])

# -------------------------------------------------------------------- Timeline
with tabs[0]:
    st.subheader("Playlist timeline explorer")
    day = st.select_slider("Snapshot date", options=sorted(df["date"].dt.date.unique()),
                           value=sorted(df["date"].dt.date.unique())[-1])
    snap = df[df["date"].dt.date == day].sort_values("position")
    st.dataframe(snap[["position", "song", "artist", "popularity", "rank_change",
                       "album_type", "is_explicit"]], hide_index=True, width="stretch")
    ee = entry_exit(df)
    if not ee.empty:
        st.plotly_chart(px.line(ee, x="date", y=["entries", "exits"],
                                title="Daily new entries vs exits (churn)"), width="stretch")
    col1, col2 = st.columns(2)
    moves = df.dropna(subset=["rank_change"])
    cols = ["date", "song", "artist", "prev_position", "position", "rank_change"]
    col1.markdown("**Fastest risers (single-day jump)**")
    col1.dataframe(moves.nlargest(10, "rank_change")[cols], hide_index=True)
    col2.markdown("**Sharpest decliners**")
    col2.dataframe(moves.nsmallest(10, "rank_change")[cols], hide_index=True)

# ---------------------------------------------------------------- Song trends
with tabs[1]:
    st.subheader("Song ranking trend charts")
    default = songs.nlargest(5, "days_on_chart")["song_id"].tolist()
    pick = st.multiselect("Songs to plot", sorted(songs["song_id"]), default=default)
    if pick:
        sub = df[df["song_id"].isin(pick)]
        fig = px.line(sub, x="date", y="position", color="song_id", markers=False)
        fig.update_yaxes(autorange="reversed", title="Rank (1 = top)")
        st.plotly_chart(fig, width="stretch")
        st.plotly_chart(px.line(sub, x="date", y="popularity_trend", color="song_id",
                                title="Popularity trend (7-day rolling avg)"), width="stretch")
    a, b = st.columns(2)
    a.markdown("**Longest chart presence**")
    a.dataframe(songs.nlargest(15, "days_on_chart")[["song", "artist", "days_on_chart", "avg_rank", "best_rank"]], hide_index=True)
    b.markdown("**Highest average popularity**")
    b.dataframe(songs[songs["days_on_chart"] >= 7].nlargest(15, "avg_popularity")[["song", "artist", "avg_popularity", "days_on_chart"]], hide_index=True)
    st.plotly_chart(px.scatter(songs, x="days_on_chart", y="best_rank", color="rank_volatility",
                               hover_data=["song", "artist"], title="Peak rank vs longevity")
                    .update_yaxes(autorange="reversed"), width="stretch")

# --------------------------------------------------------------------- Artists
with tabs[2]:
    st.subheader("Artist dominance leaderboard")
    n = st.slider("Top N artists", 5, 30, 15)
    top = artists.head(n)
    st.plotly_chart(px.bar(top.iloc[::-1], x="total_appearances", y="primary_artist", orientation="h",
                           color="unique_songs", title="Total chart appearances (colour = unique songs)"),
                    width="stretch")
    st.dataframe(top.round(2), hide_index=True, width="stretch")
    monthly = df.assign(month=df["date"].dt.to_period("M").astype(str))
    monthly = monthly[monthly["primary_artist"].isin(top.head(8)["primary_artist"])]
    share = monthly.groupby(["month", "primary_artist"]).size().reset_index(name="slots")
    st.plotly_chart(px.area(share, x="month", y="slots", color="primary_artist",
                            title="Artist dominance over time (monthly chart slots)"), width="stretch")

# ------------------------------------------------------------ Popularity vs rank
with tabs[3]:
    st.subheader("Popularity vs rank")
    sample = df.sample(min(len(df), 6000), random_state=1)
    st.plotly_chart(px.scatter(sample, x="position", y="popularity", opacity=0.35,
                               hover_data=["song", "artist"], title="Popularity vs rank (sampled)"),
                    width="stretch")
    st.caption(f"Spearman correlation (rank vs popularity): {df['position'].rank().corr(df['popularity'].rank()):.3f} "
               "(negative = better-ranked songs are more popular)")
    st.plotly_chart(px.box(df, x="tier", y="popularity", color="tier",
                           title="Popularity distribution by tier"), width="stretch")
    st.plotly_chart(px.scatter(songs, x="popularity_std", y="rank_volatility", hover_data=["song", "artist"],
                               title="Popularity stability vs chart volatility"), width="stretch")

# ------------------------------------------------------------------- Content
with tabs[4]:
    st.subheader("Content attribute analysis")
    c1, c2 = st.columns(2)
    ex = songs.groupby("is_explicit")[["avg_rank", "avg_popularity", "days_on_chart"]].mean().reset_index()
    ex["is_explicit"] = ex["is_explicit"].map({True: "Explicit", False: "Non-explicit"})
    c1.markdown("**Explicit vs non-explicit (per-song averages)**")
    c1.dataframe(ex.round(2), hide_index=True)
    c1.plotly_chart(px.pie(df, names=df["is_explicit"].map({True: "Explicit", False: "Non-explicit"}),
                           title="Share of chart slots"), width="stretch")
    alb = songs.groupby("album_type")[["avg_rank", "avg_popularity", "days_on_chart"]].mean().reset_index()
    c2.markdown("**Single vs album**")
    c2.dataframe(alb.round(2), hide_index=True)
    c2.plotly_chart(px.bar(alb, x="album_type", y="days_on_chart", title="Avg days on chart by album type"),
                    width="stretch")
    st.plotly_chart(px.scatter(songs, x="duration_min", y="avg_rank", color="is_explicit",
                               hover_data=["song", "artist"], title="Duration vs average rank")
                    .update_yaxes(autorange="reversed"), width="stretch")
    st.plotly_chart(px.scatter(songs, x="total_tracks", y="days_on_chart", hover_data=["song", "artist"],
                               title="Album size vs longevity"), width="stretch")

# ------------------------------------------------------------------- Quality
with tabs[5]:
    st.subheader("Data validation report")
    st.caption("Checks run on the full dataset when it is loaded (not affected by the sidebar filters).")
    m = st.columns(4)
    m[0].metric("Raw rows", f"{report['raw_rows']:,}")
    m[1].metric("Clean rows", f"{report['clean_rows']:,}")
    m[2].metric("Days covered", f"{report['days']:,}")
    m[3].metric("Unique songs / artists", f"{report['unique_songs']:,} / {report['unique_artists']:,}")

    checks = pd.DataFrame([
        {"Check": "Rank within 1-50", "Issues found": report["invalid_rank_rows"],
         "Action": "Rows outside the range removed"},
        {"Check": "Missing values", "Issues found": report["missing_values"],
         "Action": "Rows with missing key fields dropped"},
        {"Check": "Duplicate song-date entries", "Issues found": report["duplicate_song_date_rows"],
         "Action": "Kept best rank per song per day"},
    ])
    checks["Status"] = checks["Issues found"].apply(lambda x: "Passed" if x == 0 else "Fixed")
    st.dataframe(checks, hide_index=True, width="stretch")
    st.write(f"**Date range:** {report['date_min'].date()} to {report['date_max'].date()}")

    st.markdown("**Rows per day (should be 50)**")
    per_day = df_all.groupby("date").size().reset_index(name="rows")
    st.plotly_chart(px.bar(per_day, x="date", y="rows"), width="stretch")
    st.markdown("**Sample of cleaned data**")
    st.dataframe(df_all.drop(columns=["album_cover_url"]).head(20), hide_index=True, width="stretch")
