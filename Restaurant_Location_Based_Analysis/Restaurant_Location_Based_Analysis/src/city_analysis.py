"""City counts and statistics."""
import pandas as pd

from src.data_preprocessing import STATS_DIR

MIN_SAMPLE = 20  # smallest number of restaurants used to rank cities


def cuisine_table(df):
    """One row per restaurant and cuisine."""
    out = df.assign(Cuisine=df["Cuisines"].str.split(",")).explode("Cuisine")
    out["Cuisine"] = out["Cuisine"].str.strip()
    return out[out["Cuisine"] != "Unknown"]


def city_statistics(df):
    groups = df.groupby("City")
    stats = pd.DataFrame({
        "Restaurants": groups.size(),
        "Rated restaurants": groups["Rating"].count(),
        "Average rating": groups["Rating"].mean(),
        "Average price range": groups["Price range"].mean(),
        "Online delivery %": groups["Has Online delivery"].apply(
            lambda s: s.eq("Yes").mean() * 100),
    })
    counts = cuisine_table(df).groupby(["City", "Cuisine"]).size().rename("n").reset_index()
    counts = counts.sort_values(["City", "n", "Cuisine"], ascending=[True, False, True])
    stats["Top 3 cuisines"] = counts.groupby("City").head(3).groupby("City").apply(
        lambda g: ", ".join(f"{c} ({n})" for c, n in zip(g["Cuisine"], g["n"])))
    # Cost is averaged only when a city uses a single currency (0 = not recorded).
    priced = df[df["Average Cost for two"] > 0].groupby("City")
    single = priced["Currency"].nunique() == 1
    stats["Average cost for two"] = priced["Average Cost for two"].mean().where(single)
    stats["Currency"] = priced["Currency"].first().where(single, "Mixed")
    stats["Share of all restaurants %"] = stats["Restaurants"] / len(df) * 100
    return stats.sort_values("Restaurants", ascending=False).round(2)


def concentration_tables(df):
    """Busiest grid cells (0.01 degree, about 1 km) and localities."""
    good = df[df["Coordinate status"] == "valid"]
    grid = (good.assign(Lat=good["Latitude"].round(2), Lon=good["Longitude"].round(2))
            .groupby(["Lat", "Lon"])
            .agg(Restaurants=("Restaurant ID", "size"), City=("City", "first"),
                 Locality=("Locality", lambda s: s.mode().iat[0]))
            .reset_index().sort_values("Restaurants", ascending=False))
    localities = (df.groupby(["City", "Locality"]).size().rename("Restaurants")
                  .reset_index().sort_values("Restaurants", ascending=False))
    return grid, localities


def save_statistics(df):
    STATS_DIR.mkdir(parents=True, exist_ok=True)
    stats = city_statistics(df)
    grid, localities = concentration_tables(df)
    cuisines = cuisine_table(df)["Cuisine"].value_counts().rename("Restaurants")
    prices = df["Price range"].value_counts().sort_index().rename("Restaurants")
    for name, table, index in [
        ("city_statistics", stats, True), ("grid_concentration", grid, False),
        ("locality_concentration", localities, False),
        ("cuisine_popularity", cuisines, True), ("price_range_distribution", prices, True),
    ]:
        table.to_csv(STATS_DIR / f"{name}.csv", index=index, encoding="utf-8-sig")
    return stats, grid, localities, cuisines
