"""Builds the 3D bus ride page (Three.js, bundled so it works offline)."""
import base64
import json
import math
import statistics
from pathlib import Path

from lang import LANGUAGES

HERE = Path(__file__).parent


def stop_photos(names):
    """Your own photos: photos/<stop name>.jpg (or .jpeg / .png)."""
    found = {}
    for name in names:
        for ext, kind in ((".jpg", "jpeg"), (".jpeg", "jpeg"), (".png", "png")):
            file = HERE / "photos" / (name + ext)
            if file.exists():
                data = base64.b64encode(file.read_bytes()).decode()
                found[name] = f"data:image/{kind};base64,{data}"
                break
    return found


def build(path, pos, roads, night=False, rain=False, words=None):
    """path is the list of (stop, bus) pairs returned by BFS or Dijkstra."""
    names = [s for s, _ in path]
    # draw only the area around the route, and fit the scale to the stop spacing
    typical = statistics.median(math.dist(*(pos[s] for s in road)) for road in roads) or 1
    near = {s for s in pos if any(math.dist(pos[s], pos[n]) <= typical * 4 for n in names)}
    local = {r: v for r, v in roads.items() if r <= near}
    data = {
        "scale": 170 / typical,
        "pos": {s: pos[s] for s in near}, "path": names, "buses": [b for _, b in path[1:]],
        "km": [roads[frozenset(p)][0] for p in zip(names, names[1:])],
        "roads": [[*sorted(r), flood] for r, (_, flood) in local.items()],
        "words": words or LANGUAGES["English"], "night": night, "rain": rain, "photos": stop_photos(names),
    }
    html = (HERE / "ride.html").read_text(encoding="utf-8")
    html = html.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    return html.replace("__THREE__", (HERE / "three.min.js").read_text(encoding="utf-8"))
