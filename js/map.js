// Initializes the MapLibre GL JS map and renders permit points.
// Exposes window.jaloMap (the map instance) and a flyToPermit() helper
// so sidebar.js can interact with the map.

(function () {
    'use strict';

    const map = new maplibregl.Map({
        container: 'map',
        // Free demo style from the MapLibre project. Swap for your own style/tiles.
        style: 'https://demotiles.maplibre.org/style.json',
        center: [-73.985, 40.748],
        zoom: 13
    });

    map.addControl(new maplibregl.NavigationControl(), 'top-right');

    map.on('load', () => {
        map.addSource('permits', {
            type: 'geojson',
            data: window.PERMIT_DATA
        });

        map.addLayer({
            id: 'permits-circles',
            type: 'circle',
            source: 'permits',
            paint: {
                'circle-radius': 8,
                'circle-stroke-width': 2,
                'circle-stroke-color': '#ffffff',
                'circle-color': [
                    'match',
                    ['get', 'status'],
                    'approved', '#2b8a3e',
                    'pending', '#e67700',
                    'rejected', '#c92a2a',
                    '#868e96'
                ]
            }
        });

        // Popup on click.
        map.on('click', 'permits-circles', (e) => {
            const f = e.features[0];
            new maplibregl.Popup()
                .setLngLat(f.geometry.coordinates)
                .setHTML(
                    `<strong>${f.properties.name}</strong><br>` +
                    `Status: ${f.properties.status}<br>` +
                    `ID: ${f.properties.id}`
                )
                .addTo(map);
        });

        map.on('mouseenter', 'permits-circles', () => {
            map.getCanvas().style.cursor = 'pointer';
        });
        map.on('mouseleave', 'permits-circles', () => {
            map.getCanvas().style.cursor = '';
        });
    });

    // Helper used by the sidebar to focus a permit by id.
    function flyToPermit(id) {
        const feature = window.PERMIT_DATA.features.find(
            (f) => f.properties.id === id
        );
        if (!feature) return;
        map.flyTo({center: feature.geometry.coordinates, zoom: 16});
    }

    window.jaloMap = map;
    window.flyToPermit = flyToPermit;
})();
