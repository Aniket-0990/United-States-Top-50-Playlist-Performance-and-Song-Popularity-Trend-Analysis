"""Data ingestion, validation and feature engineering for the US Top 50 project."""
import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_PATH = os.path.join(BASE_DIR, "data", "Atlantic_United_States.csv")


def load_and_clean(path: str = RAW_PATH):
    """Load raw CSV, validate it and return (clean_df, validation_report)."""
    df = pd.read_csv(path)
    report = {"raw_rows": len(df)}

    # 1. Parse dates (file uses dd-mm-yyyy)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")

    # 2. Validate rank range 1-50
    bad_rank = ~df["position"].between(1, 50)
    report["invalid_rank_rows"] = int(bad_rank.sum())
    df = df[~bad_rank]

    # 3. Missing values
    report["missing_values"] = int(df.isna().sum().sum())
    df = df.dropna(subset=["date", "position", "song", "artist"])

    # 4. Standardise text
    df["song"] = df["song"].str.strip()
    df["artist"] = (df["artist"].str.strip()
                    .str.replace(r"\s+", " ", regex=True)
                    .str.replace(r"\s*,\s*", ", ", regex=True))
    protected = {"Tyler, The Creator": "Tyler The Creator", "Earth, Wind & Fire": "Earth Wind and Fire"}
    tmp = df["artist"].replace(protected, regex=False)
    for k, v in protected.items():
        tmp = tmp.str.replace(k, v, regex=False)
    df["primary_artist"] = tmp.str.split(r",|&| feat\.? | x ", regex=True).str[0].str.strip()

    # 5. Duplicate handling. Song title alone is NOT unique (covers/same title),
    #    so identity = song + artist.
    df["song_id"] = df["song"] + " — " + df["artist"]
    dup = df.duplicated(["date", "song_id"], keep=False)
    report["duplicate_song_date_rows"] = int(df.duplicated(["date", "song_id"]).sum())
    df = (df.sort_values(["date", "song_id", "position"])
            .drop_duplicates(["date", "song_id"], keep="first"))

    # 6. Dates that still have >50 rows (double snapshot) -> keep top 50 by rank
    df = df.sort_values(["date", "position"])
    df = df.groupby("date", group_keys=False).head(50)

    report["clean_rows"] = len(df)
    report["days"] = int(df["date"].nunique())
    report["date_min"] = df["date"].min()
    report["date_max"] = df["date"].max()
    report["unique_songs"] = int(df["song_id"].nunique())
    report["unique_artists"] = int(df["primary_artist"].nunique())

    # 7. Derived row-level features
    df["duration_min"] = df["duration_ms"] / 60000
    df["is_explicit"] = df["is_explicit"].astype(bool)
    df["tier"] = pd.cut(df["position"], [0, 10, 20, 50],
                        labels=["Top 10", "Top 11-20", "Top 21-50"])
    df = df.sort_values(["song_id", "date"]).reset_index(drop=True)
    df["prev_position"] = df.groupby("song_id")["position"].shift(1)
    df["prev_date"] = df.groupby("song_id")["date"].shift(1)
    consecutive = (df["date"] - df["prev_date"]).dt.days == 1
    df["rank_change"] = np.where(consecutive, df["prev_position"] - df["position"], np.nan)  # +ve = climbed
    df["popularity_trend"] = (df.groupby("song_id")["popularity"]
                                .transform(lambda s: s.rolling(7, min_periods=1).mean()))
    return df.sort_values(["date", "position"]).reset_index(drop=True), report


def song_features(df: pd.DataFrame) -> pd.DataFrame:
    """One row per song with the derived KPIs from the brief."""
    g = df.groupby("song_id")
    s = g.agg(song=("song", "first"), artist=("artist", "first"),
              primary_artist=("primary_artist", "first"),
              days_on_chart=("date", "nunique"),
              first_date=("date", "min"), last_date=("date", "max"),
              avg_rank=("position", "mean"), best_rank=("position", "min"),
              rank_volatility=("position", "std"),
              avg_popularity=("popularity", "mean"),
              popularity_std=("popularity", "std"),
              duration_min=("duration_min", "first"),
              is_explicit=("is_explicit", "first"),
              album_type=("album_type", "first"),
              total_tracks=("total_tracks", "first")).reset_index()
    s["rank_volatility"] = s["rank_volatility"].fillna(0)
    s["popularity_std"] = s["popularity_std"].fillna(0)
    s["span_days"] = (s["last_date"] - s["first_date"]).dt.days + 1
    return s


def artist_features(df: pd.DataFrame) -> pd.DataFrame:
    total_slots = len(df)
    a = df.groupby("primary_artist").agg(
        unique_songs=("song_id", "nunique"),
        days_on_chart=("date", "nunique"),
        total_appearances=("song_id", "size"),
        avg_rank=("position", "mean"),
        best_rank=("position", "min"),
        avg_popularity=("popularity", "mean")).reset_index()
    a["dominance_index"] = a["total_appearances"] / total_slots * 100  # % of all chart slots
    return a.sort_values("total_appearances", ascending=False).reset_index(drop=True)


def entry_exit(df: pd.DataFrame) -> pd.DataFrame:
    """Daily number of new entries and exits."""
    days = sorted(df["date"].unique())
    sets = df.groupby("date")["song_id"].apply(set)
    rows = []
    for prev, cur in zip(days[:-1], days[1:]):
        if (cur - prev).days != 1:
            continue
        rows.append({"date": cur, "entries": len(sets[cur] - sets[prev]),
                     "exits": len(sets[prev] - sets[cur])})
    return pd.DataFrame(rows)
