// Kansas oversize/overweight permit data for the POC.
// In a real app this would be fetched from an API or a GeoJSON endpoint.
// Exposed on window so the non-module scripts can share it.

window.permitData = {
    permitNumber: 26041398,
    carrier: 'American Heavy Haul Inc',
    expires: '05/27/2026',
    origin: { name: 'I-70 CO Line', lat: 38.9, lng: -102.05 },
    destination: { name: 'US-36 MO Line', lat: 39.98, lng: -95.08 },
    waypoints: [
        { name: 'US-77 junction', lat: 38.35, lng: -96.98 },
        { name: 'Manhattan KS', lat: 39.18, lng: -96.57 },
        { name: 'US-75 junction', lat: 39.84, lng: -95.73 }
    ],
    vehicle: {
        length: '115ft',
        width: '14ft 7in',
        height: '15ft 2in',
        grossWeight: 144000
    },
    restrictions: [
        'Wamego: call (785) 456-9119 at least 1 hour before entry',
        'Topeka: no movement 7-9am or 4-6:30pm on weekdays',
        'Front and rear escort required — load exceeds 14ft width'
    ]
};
