# RouteSense-3D-Transit-Visualization

RouteSense Bengaluru is an interactive smart transportation platform that visualizes Bengaluru's bus routes, road networks, bus stops, and landmarks using Python, Streamlit, Plotly, and Three.js. It offers interactive 3D visualization and aims to improve urban mobility awareness through digital mapping and smart route exploration.

## Run

    pip install -r requirements.txt
    streamlit run app.py

The stops, distances, fares and safety scores are made-up sample data.
Replace the three CSV files with your own survey:

- stops.csv: stop name, safety score (1 = poor, 5 = good), x, y (position on
  the map: x increases to the east, y to the north)
- roads.csv: from, to, km, flood (1 = flood-prone)
- buses.csv: bus number, fare, stops in order separated by |

Assumptions: buses run both ways, flat fare per boarding, 20 km/h average,
peak hour is 1.8x slower, 8 minutes per bus change. Waiting for the first bus
is ignored.

The 3D ride (ride.py, ride.html) uses Three.js r160 (MIT licence), bundled as
three.min.js. It is a visual simulation: speed and buildings are not to scale.

Real stop photos: put them in the photos folder, named exactly like the stop
(for example photos/Central.jpg). Each appears as the bus approaches that stop.

## Real city map

    python import_city.py "Your City, India"

This downloads bus stops and routes from OpenStreetMap, and the app then shows
them on a real street map. Check the result: coverage varies a lot by city.
Distances are estimated (straight line x 1.3). Fares (Rs 15), safety (3) and
flood flags (0) are placeholders to edit. To go back to the sample city, copy
the three files from the backup folder.

## Bengaluru demo

The default data is a Bengaluru demo network (python make_bengaluru.py rebuilds
it). It is not BMTC data. The earlier fictional city is in the backup folder.
