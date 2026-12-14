"""Replace the sample city with real bus data from OpenStreetMap.

    python import_city.py "Mysuru, India"

Needs internet. The old CSV files are copied to the backup folder first.
"""
import csv
import json
import math
import shutil
import statistics
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
AGENT = {"User-Agent": "RouteSense-student-project/1.0"}
MAX_ROUTES = 25


def get(url, data=None):
    request = urllib.request.Request(url, data=data, headers=AGENT)
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def download(city):
    query = urllib.parse.urlencode({"q": city, "format": "json", "limit": 1})
    places = get("https://nominatim.openstreetmap.org/search?" + query)
    if not places:
        sys.exit(f"City not found: {city}")
    south, north, west, east = places[0]["boundingbox"]
    overpass = (f'[out:json][timeout:90];relation["route"="bus"]'
                f'({south},{west},{north},{east});out body;node(r);out body;')
    return get("https://overpass-api.de/api/interpreter",
               urllib.parse.urlencode({"data": overpass}).encode())["elements"]


def km_between(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 12742 * math.asin(math.sqrt(h))


def convert(elements):
    nodes = {e["id"]: e for e in elements if e["type"] == "node"}
    where, routes = {}, {}
    for rel in (e for e in elements if e["type"] == "relation"):
        number = rel.get("tags", {}).get("ref")
        if not number:
            continue
        for role in ("stop", "platform"):
            names = []
            for m in rel["members"]:
                node = nodes.get(m["ref"]) if m["type"] == "node" else None
                if not node or not m.get("role", "").startswith(role):
                    continue
                name = node.get("tags", {}).get("name:en") or node.get("tags", {}).get("name")
                if not name:
                    continue
                name = name.replace("|", " ").replace("/", " ").strip()
                point = (node["lat"], node["lon"])
                # same name far away = a different stop
                if name in where and km_between(where[name], point) > 0.6:
                    name = f"{name} ({m['ref']})"
                where.setdefault(name, point)
                if not names or names[-1] != name:
                    names.append(name)
            if len(names) > 1:
                break
        if len(names) > len(routes.get(number, [])) and len(names) > 1:
            routes[number] = names

    # keep routes that connect to each other, longest first
    waiting = sorted(routes.items(), key=lambda r: -len(r[1]))
    chosen, covered = [], set()
    while waiting and len(chosen) < MAX_ROUTES:
        match = next((r for r in waiting if not covered or covered & set(r[1])), None)
        if not match:
            break
        waiting.remove(match)
        chosen.append(match)
        covered |= set(match[1])
    return {n: where[n] for n in covered}, chosen


def save(where, routes, folder=HERE):
    backup = folder / "backup"
    backup.mkdir(exist_ok=True)
    for name in ("stops.csv", "roads.csv", "buses.csv"):
        if (folder / name).exists() and not (backup / name).exists():
            shutil.copy(folder / name, backup / name)

    lat0 = statistics.mean(p[0] for p in where.values())
    lon0 = statistics.mean(p[1] for p in where.values())

    def write(name, rows):
        with open(folder / name, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)

    write("stops.csv", [["stop", "safety", "x", "y", "lat", "lon"]] + [
        [n, 3, round((lon - lon0) * 111.32 * math.cos(math.radians(lat0)), 3),
         round((lat - lat0) * 110.57, 3), lat, lon] for n, (lat, lon) in where.items()])
    roads = {}
    for _, names in routes:
        for a, b in zip(names, names[1:]):
            km = max(round(km_between(where[a], where[b]) * 1.3, 2), 0.05)
            roads.setdefault(frozenset((a, b)), [a, b, km, 0])
    write("roads.csv", [["from", "to", "km", "flood"]] + list(roads.values()))
    write("buses.csv", [["bus", "fare", "stops"]] + [[no, 15, "|".join(s)] for no, s in routes])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: python import_city.py "Mysuru, India"')
    stops, buses = convert(download(sys.argv[1]))
    if len(stops) < 5:
        sys.exit("OpenStreetMap has too little bus data here. Nothing was changed.")
    save(stops, buses)
    print(f"Imported {len(stops)} stops and {len(buses)} bus routes.")
