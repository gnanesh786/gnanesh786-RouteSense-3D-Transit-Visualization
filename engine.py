"""Graph model plus hand-written BFS and Dijkstra. Search state = (stop, bus)."""
import csv
import heapq
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
SPEED_KMPH = 20
sys.setrecursionlimit(10000)             # for large real networks


def load():
    def rows(name):
        with open(HERE / name, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    safety = {r["stop"]: int(r["safety"]) for r in rows("stops.csv")}
    roads = {frozenset((r["from"], r["to"])): (float(r["km"]), r["flood"] == "1")
             for r in rows("roads.csv")}
    graph = {s: [] for s in safety}          # stop -> [(next_stop, bus)]
    fares = {}
    for r in rows("buses.csv"):
        fares[r["bus"]] = float(r["fare"])
        path = r["stops"].split("|")
        for a, b in zip(path, path[1:]):
            if frozenset((a, b)) not in roads:
                raise ValueError(f"Bus {r['bus']}: no road {a}-{b} in roads.csv")
            graph[a].append((b, r["bus"]))
            graph[b].append((a, r["bus"]))   # buses run both ways
    return graph, roads, fares, safety


def positions():
    """Map coordinates of each stop (x, y), used only for drawing."""
    with open(HERE / "stops.csv", newline="", encoding="utf-8") as f:
        return {r["stop"]: (float(r["x"]), float(r["y"])) for r in csv.DictReader(f)}


def latlon():
    """Real coordinates of each stop, or None for the sample city."""
    with open(HERE / "stops.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not all(r.get("lat") and r.get("lon") for r in rows):
        return None
    return {r["stop"]: (float(r["lat"]), float(r["lon"])) for r in rows}


def cost(mode, km, flood, nxt, changed, fare, safety, peak):
    """Cost of riding one road section. All values are >= 0, as Dijkstra needs."""
    if mode == "Shortest distance":
        return km
    if mode == "Student in a hurry":         # minutes
        minutes = km / SPEED_KMPH * 60 * (1.8 if peak else 1)
        return minutes + (8 if changed else 0)
    if mode == "Senior citizen":             # a bus change is very costly
        return km + (100 if changed else 0)
    if mode == "Budget traveller":           # rupees, km only breaks ties
        return (fare if changed else 0) + km * 0.001
    if mode == "Night traveller":
        return km * (1 + (5 - safety[nxt]) * 0.5)
    if mode == "Rainy day":
        return km * (10 if flood else 1)
    raise ValueError(mode)


MODES = ["Shortest distance", "Student in a hurry", "Senior citizen",
         "Budget traveller", "Night traveller", "Rainy day"]


def bfs(graph, start, goal, blocked=frozenset(), trace=None):
    """Fewest stops. Returns (path of (stop, bus), states explored)."""
    first = (start, None)
    parent = {first: None}
    queue = deque([first])
    explored = 0
    while queue:
        state = queue.popleft()
        explored += 1
        stop, bus = state
        if trace is not None:
            trace.append(stop)
        if stop == goal:
            return rebuild(parent, state), explored
        for nxt, b in graph[stop]:
            new = (nxt, b)
            if new not in parent and frozenset((stop, nxt)) not in blocked:
                parent[new] = state
                queue.append(new)
    return None, explored


def dijkstra(data, start, goal, mode, peak=False, blocked=frozenset(), trace=None):
    """Cheapest route for the chosen mode."""
    graph, roads, fares, safety = data
    first = (start, None)
    best = {first: 0}
    parent = {first: None}
    heap = [(0, 0, first)]
    count = explored = 0                     # count breaks ties in the heap
    while heap:
        d, _, state = heapq.heappop(heap)
        if d > best[state]:
            continue
        explored += 1
        stop, bus = state
        if trace is not None:
            trace.append(stop)
        if stop == goal:
            return rebuild(parent, state), explored
        for nxt, b in graph[stop]:
            road = frozenset((stop, nxt))
            if road in blocked:
                continue
            km, flood = roads[road]
            nd = d + cost(mode, km, flood, nxt, b != bus, fares[b], safety, peak)
            new = (nxt, b)
            if nd < best.get(new, float("inf")):
                best[new] = nd
                parent[new] = state
                count += 1
                heapq.heappush(heap, (nd, count, new))
    return None, explored


def rebuild(parent, state):
    path = []
    while state:
        path.append(state)
        state = parent[state]
    return path[::-1]


def summary(data, path, peak=False):
    _, roads, fares, _ = data
    km = minutes = fare = 0
    boardings = []
    for (a, prev), (b, bus) in zip(path, path[1:]):
        d = roads[frozenset((a, b))][0]
        km += d
        minutes += d / SPEED_KMPH * 60 * (1.8 if peak else 1)
        if bus != prev:
            minutes += 8 if boardings else 0
            fare += fares[bus]
            boardings.append(bus)
    return {"Stops": len(path) - 1, "Distance (km)": round(km, 2),
            "Time (min)": round(minutes, 1), "Fare (Rs)": fare,
            "Changes": max(len(boardings) - 1, 0), "Buses": " -> ".join(boardings)}


def weak_stops(graph, blocked=frozenset()):
    """Articulation points (Tarjan): closing one splits the network."""
    seen, low, found = {}, {}, set()

    def dfs(u, parent):
        seen[u] = low[u] = len(seen)
        children = 0
        for v in {n for n, _ in graph[u] if frozenset((u, n)) not in blocked}:
            if v not in seen:
                children += 1
                dfs(v, u)
                low[u] = min(low[u], low[v])
                if parent is not None and low[v] >= seen[u]:
                    found.add(u)
            elif v != parent:
                low[u] = min(low[u], seen[v])
        if parent is None and children > 1:
            found.add(u)

    for s in graph:
        if s not in seen:
            dfs(s, None)
    return sorted(found)
