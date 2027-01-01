"""Download real MODIS data for Chennai from the free ORNL DAAC web service."""
import json, pathlib, requests
from analysis import build_cells, combine

BASE = "https://modis.ornl.gov/rst/api/v1"
YEARS = (2024, 2025, 2026)  # March of each year: mostly clear skies

def get(product, band, year):
    r = requests.get(f"{BASE}/{product}/subset", headers={"Accept": "application/json"}, timeout=120,
                     params={"latitude": 13.05, "longitude": 80.215, "band": band, "startDate": f"A{year}060",
                             "endDate": f"A{year}090", "kmAboveBelow": 8, "kmLeftRight": 7})
    r.raise_for_status()
    return r.json()

if __name__ == "__main__":
    days, ndvi = {}, None
    for year in YEARS:
        print("Downloading", year)
        ndvi = get("MOD13Q1", "250m_16_days_NDVI", year)
        days[year] = build_cells(get("MOD11A2", "LST_Day_1km", year), ndvi)
    night = build_cells(get("MOD11A2", "LST_Night_1km", YEARS[-1]), ndvi)
    cells = combine(days, night)
    out = pathlib.Path(__file__).parent.parent / "data" / "real.json"
    out.write_text(json.dumps({"period": "early March to early April 2026, compared with 2024 and 2025", "cells": cells}))
    print(f"Saved {len(cells)} cells to {out}")
