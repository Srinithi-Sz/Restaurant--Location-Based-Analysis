"""Load, inspect, clean and save the restaurant data."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "dataset" / "Dataset.csv"
OUTPUT_DIR = ROOT / "outputs"
CHART_DIR = OUTPUT_DIR / "charts"
MAP_DIR = OUTPUT_DIR / "maps"
STATS_DIR = OUTPUT_DIR / "statistics"

REQUIRED = ["Restaurant ID", "Restaurant Name", "City", "Country Code", "Locality",
            "Longitude", "Latitude", "Cuisines", "Average Cost for two", "Currency",
            "Has Online delivery", "Price range", "Aggregate rating", "Votes"]
MAX_KM_FROM_CITY = 100


def load_data(path=DATA_PATH):
    if not Path(path).exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    df = pd.read_csv(path, encoding="utf-8-sig")
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing columns: {sorted(missing)}")
    return df


def distance_km(lat1, lon1, lat2, lon2):
    """Haversine distance in kilometres."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def check_coordinates(df):
    """Label each row: valid, missing, zero, out of range or far from its city."""
    lat, lon = df["Latitude"], df["Longitude"]
    status = pd.Series("valid", index=df.index)
    status[lat.isna() | lon.isna()] = "missing"
    status[(lat.abs() > 90) | (lon.abs() > 180)] = "out of range"
    # 0 is a placeholder for "not recorded" in this dataset.
    status[(lat == 0) | (lon == 0)] = "zero placeholder"
    good = df[status == "valid"]
    groups = good.groupby(["Country Code", "City"])
    centre_lat = groups["Latitude"].transform("median")
    centre_lon = groups["Longitude"].transform("median")
    size = groups["Latitude"].transform("size")
    far = distance_km(good["Latitude"], good["Longitude"], centre_lat, centre_lon)
    status[good.index[(far > MAX_KM_FROM_CITY) & (size >= 5)]] = "far from its city"
    return status


def clean_data(raw):
    """Return (cleaned data, report). No coordinates or ratings are invented."""
    df = raw.drop_duplicates().drop_duplicates(subset="Restaurant ID").copy()
    report = {"rows_before": len(raw), "rows_after": len(df),
              "duplicates_removed": len(raw) - len(df),
              "missing_values": {k: int(v) for k, v in raw.isna().sum().items() if v}}
    for column in ["City", "Cuisines", "Locality"]:
        text = df[column].fillna("").astype(str).str.strip()
        df[column] = text.replace("", "Unknown")
    for column in ["Latitude", "Longitude", "Aggregate rating"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    # A rating of 0 means "not rated", so it must not lower the averages.
    df["Rating"] = df["Aggregate rating"].where(df["Aggregate rating"].between(0.1, 5))
    df["Coordinate status"] = check_coordinates(df)
    report["unrated"] = int(df["Rating"].isna().sum())
    report["coordinate_status"] = df["Coordinate status"].value_counts().to_dict()
    return df.reset_index(drop=True), report


def save_cleaned(df):
    OUTPUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUTPUT_DIR / "cleaned_dataset.csv", index=False, encoding="utf-8-sig")
