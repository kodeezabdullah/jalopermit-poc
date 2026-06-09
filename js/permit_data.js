// Kansas oversize/overweight permit data for the POC.
// In a real app this would be fetched from an API or a GeoJSON endpoint.
// Exposed on window so the non-module scripts can share it.

window.permitData = {
    permitNumber: 26041398,
    carrier: 'American Heavy Haul Inc',
    expires: '05/27/2026',
    origin: { name: 'I-70 CO Line', lat: 39.04, lng: -102.04 },
    destination: { name: 'US-36 MO Line', lat: 39.9801, lng: -95.0856 },
    waypoints: [
        { name: 'I-70 Exit 295 / US-77 junction', lat: 38.934, lng: -97.611 },
        { name: 'US-24 Tuttle Creek Blvd / Manhattan', lat: 39.183, lng: -96.571 },
        { name: 'KS-113 North Seth Child Rd', lat: 39.195, lng: -96.558 },
        { name: 'KS-18 Fort Riley Blvd', lat: 39.118, lng: -96.814 },
        { name: 'KS-177 junction', lat: 39.114, lng: -96.816 },
        { name: 'US-24 East Poyntz Ave', lat: 39.189, lng: -96.574 },
        { name: 'US-75 junction', lat: 39.464, lng: -95.737 },
        { name: 'US-36 Seneca junction', lat: 39.837, lng: -96.068 }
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
