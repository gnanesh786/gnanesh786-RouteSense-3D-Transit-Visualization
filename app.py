import csv
import json
import time
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

import art
import engine
import gallery
import ride
import style
import ticket
from lang import LANGUAGES

st.set_page_config(page_title="RouteSense", layout="wide")
st.html(style.CSS)
data = engine.load()
graph, roads, fares, safety = data
stops = sorted(graph)
state = st.session_state

if state.get("start") not in stops:
    state.start = "Hebbal" if "Hebbal" in stops else stops[0]
if state.get("goal") not in stops:
    state.goal = "Silk Board" if "Silk Board" in stops else stops[-1]
state.setdefault("mode", engine.MODES[0])
state.setdefault("next_click", "start")


def pick_stop():
    """First map click sets From, the next one sets To."""
    points = state.city["selection"]["points"]
    if points and points[0].get("customdata"):
        name = points[0]["customdata"]
        name = name[0] if isinstance(name, list) else name
        state[state.next_click] = name
        state.next_click = "goal" if state.next_click == "start" else "start"


def set_mode(value):
    state.mode = value


with st.sidebar:
    words = LANGUAGES[st.selectbox("Language / भाषा / ಭಾಷೆ", list(LANGUAGES), key="language")]
    start = st.selectbox(words["from"], stops, key="start")
    goal = st.selectbox(words["to"], stops, key="goal")
    names_of = dict(zip(engine.MODES, words["modes"]))
    mode = st.selectbox(words["mode"], engine.MODES, key="mode", format_func=names_of.get)
    peak = st.checkbox(words["peak"], key="peak")
    names = {" - ".join(sorted(r)): r for r in roads}
    blocked = {names[n] for n in st.multiselect(words["block"], sorted(names), key="blocked")}

st.title(words["title"])
st.html(art.banner())
st.html(f"<div>{art.cursor()}</div>", unsafe_allow_javascript=True)
st.caption("Demo data: coordinates are approximate; bus numbers, fares, safety scores and "
           "flood flags are made up. Not BMTC data.")
view = st.radio("View", ["plan", "ride", "map", "analysis"], horizontal=True, key="view",
                format_func=words.get, label_visibility="collapsed")

if start == goal:
    st.info("Pick two different stops.")
    st.stop()


def timed(fn, runs=200):
    t = time.perf_counter()
    for _ in range(runs):
        result = fn()
    return result, (time.perf_counter() - t) / runs * 1000


methods = {
    "BFS (fewest stops)": lambda: engine.bfs(graph, start, goal, blocked),
    f"Dijkstra ({mode})": lambda: engine.dijkstra(data, start, goal, mode, peak, blocked),
}
table, paths = [], {}
for name, fn in methods.items():
    (path, explored), ms = timed(fn)
    if path:
        paths[name] = path
        table.append({"Method": name, "Route": " > ".join(s for s, _ in path),
                      **engine.summary(data, path, peak),
                      "States explored": explored, "Run time (ms)": round(ms, 4)})

if not table:
    st.error("No route available. Unblock a road.")
    st.stop()
chosen = paths[f"Dijkstra ({mode})"]
info = engine.summary(data, chosen, peak)
plain = engine.summary(data, paths["BFS (fewest stops)"], peak)


def used_roads(path):
    return [frozenset((a[0], b[0])) for a, b in zip(path, path[1:])]


def animation(kind, **extra):
    payload = {"kind": kind, "pos": engine.positions(), "start": start, "goal": goal,
               "roads": [sorted(r) for r in roads if r not in blocked], **extra}
    page = (Path(__file__).parent / "live.html").read_text(encoding="utf-8")
    st.iframe(page.replace("__DATA__", json.dumps(payload).replace("</", "<\\/")), height=530)


def real_map(geo):
    """Stops drawn on the real OpenStreetMap street map."""
    fig = go.Figure()

    def draw(selected, name, color, width):
        lat, lon = [], []
        for road in selected:
            a, b = sorted(road)
            lat += [geo[a][0], geo[b][0], None]
            lon += [geo[a][1], geo[b][1], None]
        fig.add_trace(go.Scattermap(lat=lat, lon=lon, mode="lines", name=name,
                                    hoverinfo="skip", line=dict(color=color, width=width)))

    draw(roads, "Bus network", "#6b7280", 2)
    draw([r for r, (_, flood) in roads.items() if flood], "Flood-prone", "#2b8cd6", 3)
    draw(used_roads(paths[f"Dijkstra ({mode})"]), "Dijkstra route", "#1a9850", 8)
    draw(used_roads(paths["BFS (fewest stops)"]), "BFS route", "#f28e2b", 3)
    draw(blocked, "Blocked", "#d62728", 5)
    fig.add_trace(go.Scattermap(
        lat=[geo[s][0] for s in stops], lon=[geo[s][1] for s in stops],
        mode="markers", showlegend=False, text=stops, customdata=stops, hoverinfo="text",
        marker=dict(size=[18 if s in (start, goal) else 8 for s in stops],
                    color=["#1a9850" if s == start else "#d62728" if s == goal else "#222"
                           for s in stops])))
    fig.update_layout(
        height=700, margin=dict(l=0, r=0, t=30, b=0), legend=dict(orientation="h", y=1.05),
        map=dict(style="open-street-map", zoom=12,
                 center=dict(lat=(geo[start][0] + geo[goal][0]) / 2,
                             lon=(geo[start][1] + geo[goal][1]) / 2)))
    st.plotly_chart(fig, config={"scrollZoom": True})
    st.caption("Lines join stops directly and do not follow every street bend.")


def drawn_map():
    pos = engine.positions()
    fig = go.Figure()


    def lines(selected, name, color, width, dash="solid"):
        xs, ys = [], []
        for road in selected:
            a, b = sorted(road)
            xs += [pos[a][0], pos[b][0], None]
            ys += [pos[a][1], pos[b][1], None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=name, hoverinfo="skip",
                                 line=dict(color=color, width=width, dash=dash)))


    best_name = f"Dijkstra ({mode})"
    lines(roads, "Road", "#3a4170", 6)
    lines([r for r, (_, flood) in roads.items() if flood], "Flood-prone", "#7fb8e6", 6)
    lines(used_roads(paths[best_name]), "Dijkstra route", "#1a9850", 9)
    lines(used_roads(paths["BFS (fewest stops)"]), "BFS route", "#f28e2b", 4, "dot")
    lines(blocked, "Blocked", "#d62728", 6, "dash")

    fig.add_trace(go.Scatter(
        x=[pos[s][0] for s in stops], y=[pos[s][1] for s in stops],
        mode="markers+text", text=stops, customdata=stops, textposition="top center",
        textfont=dict(size=10, color="#e5e7f5"), showlegend=False,
        marker=dict(size=[18 if s in (start, goal) else 9 for s in stops],
                    color=["#1a9850" if s == start else "#d62728" if s == goal else "#a9b1d6"
                           for s in stops]),
        hovertext=[f"{s} (safety {safety[s]}/5)" for s in stops], hoverinfo="text"))
    fig.update_layout(height=750, plot_bgcolor="#181c36", paper_bgcolor="#0f1226", margin=dict(l=0, r=0, t=30, b=0), clickmode="event+select",
                      xaxis=dict(visible=False),
                      yaxis=dict(visible=False, scaleanchor="x"),
                      legend=dict(orientation="h", y=1.04), dragmode="pan")
    st.plotly_chart(fig, config={"scrollZoom": True}, key="city",
                    on_select=pick_stop, selection_mode="points")
    st.caption("Start is the large green dot, destination the large red dot. Scroll to zoom, drag to move.")




if view == "plan":
    cards = [("fastest", "Student in a hurry"), ("cheapest", "Budget traveller"),
             ("changes", "Senior citizen")]
    for column, (key, card_mode) in zip(st.columns(3), cards):
        path, _ = engine.dijkstra(data, start, goal, card_mode, peak, blocked)
        s = engine.summary(data, path, peak)
        with column.container(border=True, key=f"card_{key}"):
            st.subheader(words[key])
            big = {"fastest": (s["Time (min)"], "min"), "cheapest": (f"Rs {s['Fare (Rs)']:.0f}", ""),
                   "changes": (s["Changes"], "changes")}[key]
            st.html(f'<div class="big">{big[0]} <small>{big[1]}</small></div>')
            st.write({"fastest": f"Rs {s['Fare (Rs)']:.0f}", "cheapest": f"{s['Time (min)']} min",
                      "changes": f"{s['Time (min)']} min · Rs {s['Fare (Rs)']:.0f}"}[key])
            st.write(f"{s['Distance (km)']} km · changes: {s['Changes']} · bus {s['Buses']}")
            st.button(words["show"], key=key, on_click=set_mode, args=(card_mode,))

    st.subheader("Your route compared with the fewest-stops (BFS) route")
    for column, (label, key, unit) in zip(st.columns(4), [
            ("Distance", "Distance (km)", " km"), ("Time", "Time (min)", " min"),
            ("Fare", "Fare (Rs)", " Rs"), ("Bus changes", "Changes", "")]):
        diff = round(info[key] - plain[key], 2)
        column.metric(label, f"{info[key]:g}{unit}",
                      f"{diff:+g}{unit}" if diff else "same", delta_color="inverse" if diff else "off")
    st.write(" → ".join(s for s, _ in chosen))
    st.download_button(words["ticket"], ticket.build(start, goal, info),
                       "demo_ticket.png", "image/png")
    gallery.show_gallery()
elif view == "ride":
    choice = st.radio("Route to ride", list(paths), index=len(paths) - 1, horizontal=True)
    st.iframe(ride.build(paths[choice], engine.positions(), roads, words=words,
                         night=mode == "Night traveller", rain=mode == "Rainy day"), height=545)

elif view == "map":
    kind = st.radio("Map type", ["Pick stops", "Street map", "Live buses (simulated)"], horizontal=True)
    if kind == "Pick stops":
        st.write(f"Click a stop to set **{words[state.next_click == 'start' and 'from' or 'to']}**.")
        drawn_map()
    elif kind == "Street map":
        if engine.latlon():
            real_map(engine.latlon())
        else:
            st.info("This city has no real coordinates.")
    else:
        with open(Path(__file__).parent / "buses.csv", newline="", encoding="utf-8") as f:
            routes = [(r["bus"], r["stops"].split("|")) for r in csv.DictReader(f)]
        animation("live", routes=routes, mine=[b for _, b in chosen[1:2]],
                  km={"|".join(sorted(r)): km for r, (km, _) in roads.items()})

else:
    st.dataframe(table, hide_index=True)
    st.subheader("Algorithm race")
    first, second = [], []
    engine.bfs(graph, start, goal, blocked, trace=first)
    engine.dijkstra(data, start, goal, mode, peak, blocked, trace=second)
    animation("race", race=[
        {"name": "BFS", "color": "#fb923c", "order": first,
         "path": [s for s, _ in paths["BFS (fewest stops)"]]},
        {"name": "Dijkstra", "color": "#34d399", "order": second,
         "path": [s for s, _ in chosen]}])
    st.subheader("Weakest stops")
    st.write(", ".join(engine.weak_stops(graph, blocked)) or "None")
