// Initializes the MapLibre GL JS map and renders the permit route.
// Pulls origin -> waypoints -> destination from window.permitData,
// fetches route geometry from the OSRM public API, and draws it.
// Exposes window.jaloMap (the map instance) for sidebar.js to use.

(function () {
    'use strict';

    const map = new maplibregl.Map({
        container: 'map',
        // Free OpenFreeMap "liberty" style — full road-level vector basemap.
        style: 'https://tiles.openfreemap.org/styles/liberty',
        center: [-98.5, 39.0],
        zoom: 6
    });

    map.addControl(new maplibregl.NavigationControl(), 'top-right');

    // Ordered list of route points: origin, waypoints (in order), destination.
    function getRoutePoints() {
        const data = window.permitData;
        return [data.origin, ...data.waypoints, data.destination];
    }

    // OSRM expects "lng,lat;lng,lat;..." in the URL path.
    function toOsrmCoordinates(points) {
        return points.map((p) => `${p.lng},${p.lat}`).join(';');
    }

    async function fetchRoute(points) {
        const coords = toOsrmCoordinates(points);
        const url =
            `https://router.project-osrm.org/route/v1/driving/${coords}` +
            '?overview=full&geometries=geojson';

        const res = await fetch(url);
        if (!res.ok) {
            throw new Error(`OSRM request failed: ${res.status}`);
        }
        const json = await res.json();
        if (!json.routes || !json.routes.length) {
            throw new Error('OSRM returned no routes');
        }
        return json.routes[0];
    }

    function drawRoute(geometry) {
        map.addSource('route', {
            type: 'geojson',
            data: {
                type: 'Feature',
                properties: {},
                geometry: geometry
            }
        });

        map.addLayer({
            id: 'route-line',
            type: 'line',
            source: 'route',
            layout: {
                'line-join': 'round',
                'line-cap': 'round'
            },
            paint: {
                'line-color': '#e74c3c',
                'line-width': 4
            }
        });
    }

    function addEndpointMarkers() {
        const data = window.permitData;

        new maplibregl.Marker({ color: '#2ecc71' })
            .setLngLat([data.origin.lng, data.origin.lat])
            .addTo(map);

        new maplibregl.Marker({ color: '#e74c3c' })
            .setLngLat([data.destination.lng, data.destination.lat])
            .addTo(map);
    }

    map.on('load', async () => {
        const points = getRoutePoints();
        addEndpointMarkers();

        try {
            const route = await fetchRoute(points);
            drawRoute(route.geometry);

            // Report driving distance (meters) so the sidebar can show miles.
            window.dispatchEvent(new CustomEvent('jalo:route', {
                detail: { distance: route.distance }
            }));
        } catch (err) {
            console.error('Failed to load route from OSRM:', err);
        }
    });

    window.jaloMap = map;
})();
