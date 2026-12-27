# 📍 Restaurant Location-Based Analysis

## Overview
Geographical analysis of 9,551 restaurants using location, city, ratings, cuisines and price ranges.

## Objectives
Map restaurant locations, compare cities, find popular cuisines and report patterns and data limitations.

## Technologies
Python, Pandas, NumPy, Matplotlib, Seaborn, Folium, Jupyter Notebook.

## Folder structure
```
Restaurant_Location_Based_Analysis/
├── dataset/Dataset.csv
├── src/          preprocessing, city analysis, maps, charts, insights
├── notebooks/Restaurant_Location_Analysis.ipynb
├── outputs/
│   ├── cleaned_dataset.csv
│   ├── insights.md
│   ├── charts/
│   ├── maps/
│   └── statistics/
├── main.py
├── requirements.txt
└── README.md
```

## Installation
```bash
python -m pip install -r requirements.txt
```

## Run
```bash
python main.py
python -m notebook notebooks/Restaurant_Location_Analysis.ipynb
```
Open the maps in `outputs/maps/` with a web browser. Map tiles need internet. GitHub does not render these large HTML maps in the file view.

## Visualizations
**Top 10 cities**

![Top 10 cities](outputs/charts/01_top10_cities.png)

**Average rating by city**

![Average rating by city](outputs/charts/02_average_rating_by_city.png)

**Popular cuisines**

![Popular cuisines](outputs/charts/03_popular_cuisines.png)

**Price range**

![Price range](outputs/charts/04_price_range.png)

**Geographical distribution**

![Geographical distribution](outputs/charts/05_geographical_distribution.png)

**Delhi NCR concentration**

![Delhi NCR concentration](outputs/charts/06_delhi_ncr_concentration.png)

**Busiest localities**

![Busiest localities](outputs/charts/07_top_localities.png)

## Findings
### Concentration
- New Delhi has the most restaurants: 5,473 (57.3% of 9,551).
- The five Delhi NCR cities together hold 7,947 restaurants (83.2%).
- 46 city/cities share the lowest count of 1: for example Armidale, Balingup, Bandung, Beechworth, Chatham-Kent, Clatskanie, Cochrane, Consort (full list in city_statistics.csv).
- The median city has only 20 restaurants.
- Busiest locality: Connaught Place, New Delhi (122).
- Busiest grid cell of about 1 km: near Connaught Place, New Delhi (147 restaurants).

### Geographical patterns
- Country code 1 accounts for 90.6% of restaurants; the data spans 15 country codes and 141 cities.
- Points are heavily clustered around Delhi NCR, with small, scattered groups elsewhere.

### Ratings (cities with at least 20 rated restaurants)
- London: 4.54 from 20 rated
- Orlando: 4.47 from 20 rated
- Tampa Bay: 4.41 from 20 rated
- Rest of Hawaii: 4.41 from 20 rated
- Bangalore: 4.38 from 20 rated
- For comparison, New Delhi averages 3.30.

### Cuisines and services
- Most common cuisines overall: North Indian (3,960), Chinese (2,735), Fast Food (1,986), Mughlai (995), Italian (764).
- New Delhi: North Indian (2425), Chinese (1638), Fast Food (1304)
- Gurgaon: North Indian (508), Chinese (324), Fast Food (220)
- Noida: North Indian (532), Chinese (384), Fast Food (265)
- Faridabad: North Indian (122), Chinese (96), Fast Food (69)
- Ghaziabad: North Indian (10), Fast Food (8), Chinese (6)
- Online delivery is offered by 25.7% of all restaurants.

### Data quality and limitations
- Coordinate check: valid: 9,041, zero placeholder: 499, far from its city: 11. Only valid points are mapped; no coordinates were filled in.
- 2,148 restaurants are unrated and left out of rating averages.
- Counts describe this dataset only, not every restaurant that exists in a city.
- 73 cities have only 20 to 25 restaurants. They look like small samples, so their high averages should not be compared directly with large cities.
- Coordinates more than 100 km from the city's median point are flagged; some may be correct for wide regions.
- Price range is relative to the local market. Cost is not compared across currencies.
