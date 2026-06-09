// Sample permit data for the POC.
// In a real app this would be fetched from an API or a GeoJSON endpoint.
// Exposed on window so the non-module scripts can share it.

window.PERMIT_DATA = {
    type: 'FeatureCollection',
    features: [
        {
            type: 'Feature',
            properties: {
                id: 'P-1001',
                name: 'Downtown Cafe Patio',
                status: 'approved'
            },
            geometry: {
                type: 'Point',
                coordinates: [-73.9857, 40.7484]
            }
        },
        {
            type: 'Feature',
            properties: {
                id: 'P-1002',
                name: 'Riverside Market Stall',
                status: 'pending'
            },
            geometry: {
                type: 'Point',
                coordinates: [-73.9772, 40.7527]
            }
        },
        {
            type: 'Feature',
            properties: {
                id: 'P-1003',
                name: 'Old Town Signage',
                status: 'rejected'
            },
            geometry: {
                type: 'Point',
                coordinates: [-73.9919, 40.7440]
            }
        }
    ]
};
