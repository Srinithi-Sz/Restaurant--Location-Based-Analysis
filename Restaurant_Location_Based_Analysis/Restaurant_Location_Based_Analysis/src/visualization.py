"""Static charts."""
import matplotlib.pyplot as plt
import seaborn as sns

from src.city_analysis import MIN_SAMPLE
from src.data_preprocessing import CHART_DIR


def _save(name, title, xlabel, ylabel):
    plt.title(title, fontweight="bold")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(CHART_DIR / name, dpi=150)
    plt.close()


def _bar(values, labels, name, title, xlabel, ylabel):
    plt.figure(figsize=(10, 6))
    axis = sns.barplot(x=list(values), y=[str(v) for v in labels], color="#2a9d8f")
    axis.bar_label(axis.containers[0], fmt="%g", padding=3)
    axis.margins(x=0.1)
    _save(name, title, xlabel, ylabel)


def create_charts(df, stats, grid, localities, cuisines):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    top = stats.head(10)
    _bar(top["Restaurants"], top.index, "01_top10_cities.png",
         "Top 10 Cities by Restaurant Count", "Restaurants", "City")
    rated = stats[stats["Rated restaurants"] >= MIN_SAMPLE]
    best = rated.sort_values("Average rating", ascending=False).head(15)
    _bar(best["Average rating"], best.index, "02_average_rating_by_city.png",
         f"Highest Average Ratings (cities with {MIN_SAMPLE}+ rated restaurants)",
         "Average rating", "City")
    _bar(cuisines.head(15), cuisines.head(15).index, "03_popular_cuisines.png",
         "Most Common Cuisines", "Restaurants", "Cuisine")
    prices = df["Price range"].value_counts().sort_index()
    _bar(prices, prices.index, "04_price_range.png", "Price Range Distribution",
         "Restaurants", "Price range (1 = lowest)")

    good = df[df["Coordinate status"] == "valid"]
    plt.figure(figsize=(12, 6))
    sns.scatterplot(data=good, x="Longitude", y="Latitude", s=12, color="#e76f51")
    plt.xlim(-180, 180)
    plt.ylim(-60, 75)
    _save("05_geographical_distribution.png", "Geographical Distribution (valid coordinates)",
          "Longitude", "Latitude")
    ncr = good[good["Latitude"].between(28.2, 28.9) & good["Longitude"].between(76.8, 77.6)]
    plt.figure(figsize=(9, 7))
    plt.hexbin(ncr["Longitude"], ncr["Latitude"], gridsize=60, cmap="YlOrRd", mincnt=1)
    plt.colorbar(label="Restaurants")
    _save("06_delhi_ncr_concentration.png", "Restaurant Concentration in Delhi NCR",
          "Longitude", "Latitude")
    areas = localities.head(15)
    _bar(areas["Restaurants"], areas["Locality"] + ", " + areas["City"],
         "07_top_localities.png", "Busiest Localities", "Restaurants", "Locality")
