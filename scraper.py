# scraper.py

import time
import requests
import pandas as pd

# ▶▶ User parameters:
cities  = ["Pune"]      # add as many as you like
output_csv = "restaurants_osm.csv"

# Overpass endpoint
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def build_query(city):
    """
    Build an Overpass QL query to fetch restaurants in the given city.
    We search nodes and ways with amenity=restaurant and addr:city=city.
    """
    return f"""
    [out:json][timeout:25];
    area["name"="{city}"]["boundary"="administrative"]->.searchArea;
    (
      node["amenity"="restaurant"](area.searchArea);
      way["amenity"="restaurant"](area.searchArea);
      rel["amenity"="restaurant"](area.searchArea);
    );
    out center tags;
    """

def fetch_city(city):
    """
    Query Overpass and return a list of place-dicts for that city.
    """
    q = build_query(city)
    resp = requests.post(OVERPASS_URL, data={'data': q})
    resp.raise_for_status()
    data = resp.json()

    places = []
    for el in data['elements']:
        tags = el.get('tags', {})
        places.append({
            "city":        city,
            "name":        tags.get("name"),
            "address":     ", ".join(filter(None, [
                              tags.get("addr:housenumber"),
                              tags.get("addr:street"),
                              tags.get("addr:suburb"),
                              tags.get("addr:city")
                            ])),
            "phone":       tags.get("phone") or tags.get("contact:phone"),
            "website":     tags.get("website") or tags.get("contact:website")
        })
    return places

def main():
    all_places = []
    for city in cities:
        print(f"→ Fetching restaurants in {city}…")
        places = fetch_city(city)
        print(f"   • Found {len(places)} entries.")
        all_places.extend(places)
        time.sleep(1)   # be polite to the public API

    df = pd.DataFrame(all_places)
    # drop entries without a name
    df = df[df['name'].notna()].drop_duplicates()
    df.to_csv(output_csv, index=False, encoding="utf-8-sig")
    print(f"\n✅ Saved {len(df)} restaurants to {output_csv}")

if __name__ == "__main__":
    main()
