"""Turn Natural Earth's public-domain 110m land polygons into evenly spaced land dots for the globe.

Usage: python3 create_globe_data.py path/to/ne_110m_land.geojson
Data:  https://github.com/nvkelso/natural-earth-vector/tree/master/geojson
Writes land-dots.json, a flat list of [lat, lon, lat, lon, ...] in degrees.
"""
import json
import math
import sys
from pathlib import Path

SPACING = 1.5  # degrees between dot rows
MIN_LAT = -60  # skip Antarctica, which adds dots but no story

with open(sys.argv[1], encoding="utf-8") as source:
    data = json.load(source)

polygons = []
for feature in data["features"]:
    geometry = feature["geometry"]
    parts = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    for rings in parts:
        xs = [x for x, _ in rings[0]]
        ys = [y for _, y in rings[0]]
        polygons.append((min(xs), max(xs), min(ys), max(ys), rings))


def inside(lon, lat):
    for min_x, max_x, min_y, max_y, rings in polygons:
        if not (min_x <= lon <= max_x and min_y <= lat <= max_y):
            continue
        hit = False
        for ring in rings:
            j = len(ring) - 1
            for i in range(len(ring)):
                xi, yi = ring[i]
                xj, yj = ring[j]
                if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                    hit = not hit
                j = i
        if hit:
            return True
    return False


dots = []
lat = 84.0
while lat >= MIN_LAT:
    step = SPACING / max(math.cos(math.radians(lat)), 0.2)
    lon = -180.0
    while lon < 180:
        if inside(lon, lat):
            dots.extend([round(lat, 1), round(lon, 1)])
        lon += step
    lat -= SPACING

Path(__file__).with_name("land-dots.json").write_text(json.dumps(dots, separators=(",", ":")), encoding="utf-8")
print(f"{len(dots) // 2} land dots")
