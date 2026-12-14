"""Bengaluru demo network. Coordinates are approximate; route numbers, fares,
safety scores and flood flags are made up for the demo. Not BMTC data."""
import csv
import import_city as ic

AREAS = """Majestic,12.9767,77.5713
KR Market,12.9622,77.5760
Vidhana Soudha,12.9796,77.5907
MG Road,12.9755,77.6068
Shivajinagar,12.9857,77.6040
Indiranagar,12.9784,77.6408
Domlur,12.9610,77.6387
Marathahalli,12.9569,77.7011
ITPL,12.9856,77.7360
Whitefield,12.9698,77.7500
KR Puram,13.0075,77.6959
Tin Factory,12.9974,77.6692
Hebbal,13.0358,77.5970
Yelahanka,13.1007,77.5963
Airport,13.1986,77.7066
Manyata Tech Park,13.0475,77.6210
Banaswadi,13.0142,77.6518
Mekhri Circle,13.0145,77.5833
Malleshwaram,13.0031,77.5700
Yeshwanthpur,13.0280,77.5400
Peenya,13.0285,77.5197
Rajajinagar,12.9915,77.5540
Vijayanagar,12.9719,77.5360
Nayandahalli,12.9420,77.5210
Kengeri,12.9081,77.4850
Lalbagh,12.9507,77.5848
Jayanagar,12.9250,77.5938
Banashankari,12.9250,77.5468
JP Nagar,12.9063,77.5857
Koramangala,12.9352,77.6245
BTM Layout,12.9166,77.6101
Silk Board,12.9172,77.6227
HSR Layout,12.9116,77.6474
Bellandur,12.9300,77.6780
Electronic City,12.8452,77.6602
Bannerghatta Road,12.8890,77.5970"""

ROUTES = {
    "B1": "Majestic|Vidhana Soudha|MG Road|Indiranagar|Domlur|Marathahalli|Whitefield|ITPL",
    "B2": "Majestic|KR Market|Lalbagh|Jayanagar|BTM Layout|Silk Board|Electronic City",
    "B3": "Hebbal|Manyata Tech Park|Banaswadi|Tin Factory|KR Puram|Marathahalli|Bellandur|Silk Board",
    "B4": "Majestic|Malleshwaram|Mekhri Circle|Hebbal|Yelahanka|Airport",
    "B5": "Peenya|Yeshwanthpur|Rajajinagar|Vijayanagar|Nayandahalli|Kengeri",
    "B6": "Banashankari|Jayanagar|BTM Layout|Silk Board|HSR Layout|Bellandur",
    "B7": "Shivajinagar|MG Road|Domlur|Koramangala|Silk Board",
    "B8": "Majestic|Rajajinagar|Yeshwanthpur|Mekhri Circle|Shivajinagar|Banaswadi|KR Puram|ITPL",
    "B9": "KR Market|Vijayanagar|Nayandahalli|Banashankari|JP Nagar|Bannerghatta Road|Electronic City",
    "B10": "Majestic|KR Market|Lalbagh|Koramangala|HSR Layout|Electronic City",
}
FLOOD = {"Silk Board", "Bellandur"}
SAFETY = {"MG Road": 5, "Vidhana Soudha": 5, "Indiranagar": 4, "Majestic": 4, "Peenya": 2,
          "Nayandahalli": 2, "Kengeri": 2, "Tin Factory": 2, "Airport": 5, "KR Market": 2}

where = {n: (float(a), float(o)) for n, a, o in (l.split(",") for l in AREAS.splitlines())}
ic.save(where, [(no, s.split("|")) for no, s in ROUTES.items()])


def edit(name, change):
    path = ic.HERE / name
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        change(row)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


edit("stops.csv", lambda r: r.update(safety=SAFETY.get(r["stop"], 3)))
edit("roads.csv", lambda r: r.update(flood=int(r["from"] in FLOOD or r["to"] in FLOOD)))
