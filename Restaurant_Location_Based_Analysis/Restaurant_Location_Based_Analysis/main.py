"""Run the full analysis: python main.py"""
import sys

import matplotlib

matplotlib.use("Agg")

from src.city_analysis import save_statistics
from src.data_preprocessing import OUTPUT_DIR, clean_data, load_data, save_cleaned
from src.geographical_analysis import create_maps
from src.insights import build_insights
from src.visualization import create_charts


def main():
    print("1. Loading data")
    raw = load_data()
    print(f"   Rows: {len(raw)}, columns: {raw.shape[1]}\n{raw.dtypes.to_string()}")
    print("2. Cleaning data")
    df, report = clean_data(raw)
    for key, value in report.items():
        print(f"   {key}: {value}")
    save_cleaned(df)
    print("3. City statistics")
    stats, grid, localities, cuisines = save_statistics(df)
    print(stats.head(10)[["Restaurants", "Average rating", "Online delivery %"]].to_string())
    print("4. Charts")
    create_charts(df, stats, grid, localities, cuisines)
    print("5. Maps")
    print(f"   Restaurants mapped: {create_maps(df)}")
    print("6. Findings\n")
    print(build_insights(df, report, stats, grid, localities, cuisines))
    print(f"Done. Results are in {OUTPUT_DIR}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")
