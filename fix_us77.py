import osmium, requests, os, sys

PBF = r"C:\Users\Abdullaaa\Downloads\kansas-260608.osm.pbf"
URL = "https://tntvqsaivdrvghlazmed.supabase.co/rest/v1/road_segments"
KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

if not KEY:
    sys.exit("Set SUPABASE_SERVICE_ROLE_KEY env var first")


def is_us77(ref):
    # Match "US 77" as a token so concurrencies like "US 77;US 81" are kept,
    # but K 77 / US 177 / US 277 (which merely contain "77") are excluded.
    return "US 77" in [part.strip() for part in ref.split(";")]


def to_ewkt(coords):
    pts = ", ".join(f"{lon} {lat}" for lon, lat in coords)
    return f"SRID=4326;LINESTRING({pts})"


rows = []
for obj in osmium.FileProcessor(PBF).with_locations():
    if not isinstance(obj, osmium.osm.Way): continue
    ref = obj.tags.get("ref", "")
    if not is_us77(ref): continue
    highway = obj.tags.get("highway", "")
    if not highway: continue
    coords = [(n.location.lon, n.location.lat) for n in obj.nodes if n.location.valid()]
    if len(coords) < 2: continue
    rows.append({
        "state": "KS",
        "road_ref": "US 77",
        "road_name": obj.tags.get("name"),
        "highway_type": highway,
        "geom": to_ewkt(coords)
    })

print(f"Found {len(rows)} US-77 related segments")

headers = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=minimal"
}

# Remove existing US-77 rows first so re-running replaces rather than duplicates.
d = requests.delete(f"{URL}?road_ref=eq.US 77", headers=headers, timeout=60)
print(f"Deleted existing US-77 rows - HTTP {d.status_code}")
if d.status_code not in (200, 204):
    sys.exit(f"Delete failed (HTTP {d.status_code}): {d.text[:300]}")

for i in range(0, len(rows), 500):
    batch = rows[i:i+500]
    r = requests.post(URL, headers=headers, json=batch, timeout=60)
    print(f"Inserted {min(i+500,len(rows))}/{len(rows)} - HTTP {r.status_code}")

print("Done")
