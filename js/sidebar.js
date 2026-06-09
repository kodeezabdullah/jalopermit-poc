// Renders the permit info panel in the sidebar.
// Depends on window.permitData (permit_data.js).
// Listens for the 'jalo:route' event from map.js to fill in total miles.

(function () {
    'use strict';

    const sidebar = document.getElementById('sidebar');
    if (!sidebar) return;

    const data = window.permitData;

    // Holds the OSRM driving distance in miles once map.js reports it.
    let totalMiles = null;

    function escapeHtml(value) {
        return String(value).replace(/[&<>"']/g, (c) => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#39;'
        }[c]));
    }

    function milesText() {
        if (totalMiles === null) return 'calculating…';
        return `${totalMiles.toFixed(1)} mi`;
    }

    function render() {
        const v = data.vehicle;

        const restrictions = data.restrictions
            .map((r) => `<li>${escapeHtml(r)}</li>`)
            .join('');

        sidebar.innerHTML =
            `<h1>Permit #${escapeHtml(data.permitNumber)}</h1>` +
            `<p class="subtitle">${escapeHtml(data.carrier)} · expires ${escapeHtml(data.expires)}</p>` +

            '<section class="panel-section">' +
            '<h2>Vehicle</h2>' +
            '<ul>' +
            `<li><span class="label">Length</span> ${escapeHtml(v.length)}</li>` +
            `<li><span class="label">Width</span> ${escapeHtml(v.width)}</li>` +
            `<li><span class="label">Height</span> ${escapeHtml(v.height)}</li>` +
            `<li><span class="label">Gross weight</span> ${escapeHtml(v.grossWeight.toLocaleString())} lbs</li>` +
            '</ul>' +
            '</section>' +

            '<section class="panel-section">' +
            '<h2>Route</h2>' +
            `<p class="route-endpoints">${escapeHtml(data.origin.name)} → ${escapeHtml(data.destination.name)}</p>` +
            `<p class="route-miles">Total: <span id="route-miles-value">${milesText()}</span></p>` +
            '</section>' +

            '<section class="panel-section">' +
            '<h2>Restrictions</h2>' +
            `<ul class="restrictions">${restrictions}</ul>` +
            '</section>';
    }

    // map.js dispatches this with the OSRM driving distance in meters.
    window.addEventListener('jalo:route', (e) => {
        const meters = e.detail && e.detail.distance;
        if (typeof meters === 'number') {
            totalMiles = meters / 1609.344;
            render();
        }
    });

    render();
})();
