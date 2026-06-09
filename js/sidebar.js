// Renders the permit list in the sidebar and wires clicks to the map.
// Depends on window.PERMIT_DATA (permit_data.js) and window.flyToPermit (map.js).

(function () {
    'use strict';

    const listEl = document.getElementById('permit-list');
    if (!listEl) return;

    function render() {
        listEl.innerHTML = '';

        window.PERMIT_DATA.features.forEach((feature) => {
            const {id, name, status} = feature.properties;

            const card = document.createElement('div');
            card.className = 'permit-card';
            card.innerHTML =
                `<div class="permit-name">${name}</div>` +
                `<span class="permit-status ${status}">${status}</span>`;

            card.addEventListener('click', () => {
                if (typeof window.flyToPermit === 'function') {
                    window.flyToPermit(id);
                }
            });

            listEl.appendChild(card);
        });
    }

    render();
})();
