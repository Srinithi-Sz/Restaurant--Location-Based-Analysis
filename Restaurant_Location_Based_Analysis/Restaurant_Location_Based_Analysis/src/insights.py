"""Write findings calculated from the data."""
from src.city_analysis import MIN_SAMPLE
from src.data_preprocessing import OUTPUT_DIR

NCR = ["New Delhi", "Gurgaon", "Noida", "Faridabad", "Ghaziabad"]


def build_insights(df, report, stats, grid, localities, cuisines):
    total = len(df)
    first = stats.iloc[0]
    ncr = df["City"].isin(NCR).sum()
    lowest = stats[stats["Restaurants"] == stats["Restaurants"].min()]
    ranked = stats[stats["Rated restaurants"] >= MIN_SAMPLE].sort_values(
        "Average rating", ascending=False)
    cell, area = grid.iloc[0], localities.iloc[0]
    status = report["coordinate_status"]
    lines = [
        "## Concentration",
        f"- {stats.index[0]} has the most restaurants: {int(first['Restaurants']):,} "
        f"({first['Share of all restaurants %']:.1f}% of {total:,}).",
        f"- The five Delhi NCR cities together hold {ncr:,} restaurants ({ncr / total:.1%}).",
        f"- {len(lowest)} city/cities share the lowest count of {int(stats['Restaurants'].min())}: "
        f"for example {', '.join(sorted(lowest.index)[:8])} (full list in city_statistics.csv).",
        f"- The median city has only {stats['Restaurants'].median():.0f} restaurants.",
        f"- Busiest locality: {area['Locality']}, {area['City']} ({area['Restaurants']}).",
        f"- Busiest grid cell of about 1 km: near {cell['Locality']}, {cell['City']} "
        f"({cell['Restaurants']} restaurants).",
        "", "## Geographical patterns",
        f"- Country code {df['Country Code'].mode()[0]} accounts for "
        f"{df['Country Code'].eq(df['Country Code'].mode()[0]).mean():.1%} of restaurants; "
        f"the data spans {df['Country Code'].nunique()} country codes and {len(stats)} cities.",
        "- Points are heavily clustered around Delhi NCR, with small, scattered groups elsewhere.",
        "", f"## Ratings (cities with at least {MIN_SAMPLE} rated restaurants)",
    ]
    lines += [f"- {city}: {row['Average rating']:.2f} from {int(row['Rated restaurants'])} rated"
              for city, row in ranked.head(5).iterrows()]
    if stats.index[0] in ranked.index:
        lines.append(f"- For comparison, {stats.index[0]} averages "
                     f"{ranked.loc[stats.index[0], 'Average rating']:.2f}.")
    lines += ["", "## Cuisines and services",
              "- Most common cuisines overall: " + ", ".join(
                  f"{c} ({n:,})" for c, n in cuisines.head(5).items()) + "."]
    lines += [f"- {city}: {stats.at[city, 'Top 3 cuisines']}" for city in stats.index[:5]]
    lines.append(f"- Online delivery is offered by "
                 f"{df['Has Online delivery'].eq('Yes').mean():.1%} of all restaurants.")
    lines += ["", "## Data quality and limitations",
              f"- Coordinate check: {', '.join(f'{k}: {v:,}' for k, v in status.items())}. "
              "Only valid points are mapped; no coordinates were filled in.",
              f"- {report['unrated']:,} restaurants are unrated and left out of rating averages.",
              "- Counts describe this dataset only, not every restaurant that exists in a city.",
              f"- {(stats['Restaurants'].between(20, 25)).sum()} cities have only 20 to 25 restaurants. "
              "They look like small samples, so their high averages should not be compared "
              "directly with large cities.",
              f"- Coordinates more than 100 km from the city's median point are flagged; some may "
              "be correct for wide regions.",
              "- Price range is relative to the local market. Cost is not compared across currencies."]
    text = "\n".join(lines) + "\n"
    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / "insights.md").write_text(text, encoding="utf-8")
    return text
