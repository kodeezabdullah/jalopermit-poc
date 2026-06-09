# JaloPermit POC

A proof-of-concept permit explorer built with vanilla HTML, CSS, and JavaScript,
using [MapLibre GL JS](https://maplibre.org/) loaded via CDN. No build step, no
dependencies to install.

## Features

- Interactive map (MapLibre GL JS via CDN)
- Permit points rendered from GeoJSON, color-coded by status
- Sidebar list; click a permit to fly to it on the map
- Click a map point for a popup with permit details

## Project structure

```
jalopermit-poc/
├── index.html          # Entry point; loads MapLibre from CDN + app scripts
├── README.md
├── css/
│   └── style.css       # Layout + permit card styling
└── js/
    ├── permit_data.js  # Sample permit GeoJSON (window.PERMIT_DATA)
    ├── map.js          # Map init, layers, flyToPermit() helper
    └── sidebar.js      # Renders the permit list, wires clicks to the map
```

## Running locally

Because the scripts load over CDN and there is no bundler, just serve the folder
with any static file server (opening `index.html` directly via `file://` also
works for most browsers):

```sh
# Python
python -m http.server 8000

# or Node
npx serve .
```

Then open <http://localhost:8000>.

## Notes

- The map uses the free MapLibre demo style
  (`https://demotiles.maplibre.org/style.json`). Replace it in `js/map.js` with
  your own style or tile source for production use.
- `permit_data.js` holds sample data inline; swap it for a real API/GeoJSON fetch
  as the POC evolves.
