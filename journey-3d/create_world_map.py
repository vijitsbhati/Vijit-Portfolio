"""Generate a Pacific-centred SVG from Natural Earth's public-domain 110m land GeoJSON.

Usage: python3 create_world_map.py path/to/ne_110m_land.geojson
Data: https://github.com/nvkelso/natural-earth-vector/tree/master/geojson
"""
import json
import sys
from pathlib import Path

with open(sys.argv[1], encoding="utf-8") as source:
    data = json.load(source)

paths = []
for feature in data["features"]:
    geometry = feature["geometry"]
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    for polygon in polygons:
        rings = []
        for ring in polygon:
            unwrapped = []
            for lon, lat in ring:
                if unwrapped:
                    while lon - unwrapped[-1][0] > 180:
                        lon -= 360
                    while lon - unwrapped[-1][0] < -180:
                        lon += 360
                unwrapped.append((lon, lat))
            rings.append(unwrapped)
        for offset in (-720, -360, 0, 360, 720):
            if max(lon + offset for lon, _ in rings[0]) < 35 or min(lon + offset for lon, _ in rings[0]) > 300:
                continue
            commands = []
            for ring in rings:
                points = [f"{(lon + offset - 35) * 4:.1f} {(80 - lat) * 4:.1f}" for lon, lat in ring]
                commands.append("M" + "L".join(points) + "Z")
            paths.append(f'<path d="{"".join(commands)}"/>')

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 360">'
    '<title>Land map derived from Natural Earth</title>'
    '<g fill="#e1cda6" stroke="#71877e" stroke-width="1" stroke-linejoin="round" fill-rule="evenodd">'
    + "".join(paths) + "</g></svg>"
)
Path(__file__).with_name("world-map.svg").write_text(svg, encoding="utf-8")
