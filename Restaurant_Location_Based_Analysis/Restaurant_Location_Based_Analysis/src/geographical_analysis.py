"""Interactive Folium maps (they need internet for the background tiles)."""
import html

import folium
from folium.plugins import FastMarkerCluster, HeatMap

from src.data_preprocessing import MAP_DIR

MARKER_JS = """function (row) {
  var m = L.circleMarker([row[0], row[1]],
      {radius: 6, color: row[2], fillColor: row[2], fillOpacity: 0.8});
  m.bindPopup(row[3]);
  return m;
}"""


def rating_colour(rating):
    if rating != rating:  # NaN
        return "gray"
    if rating < 3:
        return "red"
    return "orange" if rating < 4 else "green"


def _legend(map_, title, items):
    rows = "".join(f'<div><span style="color:{c}">&#9679;</span> {t}</div>' for c, t in items)
    map_.get_root().html.add_child(folium.Element(
        '<div style="position:fixed;bottom:30px;left:30px;z-index:9999;background:white;'
        f'color:black;padding:10px;border:1px solid #777"><b>{title}</b>{rows}</div>'))


def _marker_map(good, colours, title, legend, filename):
    map_ = folium.Map(location=[20, 40], zoom_start=2)
    rows = []
    for row, colour in zip(good.to_dict("records"), colours):
        rating = "Not rated" if row["Rating"] != row["Rating"] else row["Rating"]
        popup = (f"<b>{html.escape(row['Restaurant Name'])}</b><br>{html.escape(row['City'])}"
                 f"<br>{html.escape(row['Cuisines'])}<br>Rating: {rating}"
                 f"<br>Price range: {row['Price range']}")
        rows.append([row["Latitude"], row["Longitude"], colour, popup])
    FastMarkerCluster(rows, callback=MARKER_JS).add_to(map_)
    _legend(map_, title, legend)
    map_.save(MAP_DIR / filename)


def create_maps(df):
    MAP_DIR.mkdir(parents=True, exist_ok=True)
    good = df[df["Coordinate status"] == "valid"]
    _marker_map(good, good["Rating"].map(rating_colour), "Rating",
                [("green", "4.0 and above"), ("orange", "3.0 to 3.9"),
                 ("red", "below 3.0"), ("gray", "not rated")], "map_by_rating.html")
    price = {1: "green", 2: "blue", 3: "orange", 4: "red"}
    _marker_map(good, good["Price range"].map(price).fillna("gray"), "Price range",
                [(c, str(p)) for p, c in price.items()], "map_by_price_range.html")
    heat = folium.Map(location=[28.6, 77.2], zoom_start=10)
    HeatMap(good[["Latitude", "Longitude"]].values.tolist(), radius=12, blur=15).add_to(heat)
    heat.save(MAP_DIR / "concentration_heatmap.html")
    return len(good)
