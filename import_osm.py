"""Import selected Kansas highways from an OSM .pbf into Supabase.

Reads the Kansas extract with pyosmium, keeps only highway ways whose `ref`
matches one of the permitted routes, converts each way's node geometry to a
GeoJSON LineString, and bulk-inserts them into the Supabase `road_segments`
table via the PostgREST API.

The `geom` column is PostGIS geometry, so geometry is sent as EWKT
("SRID=4326;LINESTRING(lng lat, ...)"), which PostGIS casts on insert.

Auth uses the service_role key (bypasses RLS) read from the environment so the
credential is never committed:

    setx SUPABASE_SERVICE_ROLE_KEY "<key>"      # Windows, new shell after
    $env:SUPABASE_SERVICE_ROLE_KEY="<key>"      # current PowerShell session

Run:  python import_osm.py
Deps: pip install osmium requests
"""

import os
import sys

import osmium
import requests

PBF_PATH = r"C:\Users\Abdullaaa\Downloads\kansas-260608.osm.pbf"

SUPABASE_URL = "https://tntvqsaivdrvghlazmed.supabase.co"
TABLE = "road_segments"
REST_ENDPOINT = f"{SUPABASE_URL}/rest/v1/{TABLE}"

# Highways to import. OSM `ref` tags can be concatenated (e.g. "US 77;US 81"),
# so we match if a target appears among the ';'-separated values.
TARGET_REFS = {"I 70", "US 77", "US 24", "US 75", "US 36"}

BATCH_SIZE = 500


def get_service_key():
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not key:
        sys.exit(
            "Missing SUPABASE_SERVICE_ROLE_KEY environment variable.\n"
            "Set it (do NOT hardcode the key) and re-run, e.g.:\n"
            '  $env:SUPABASE_SERVICE_ROLE_KEY="<your service_role key>"'
        )
    return key


def ref_matches(ref_tag):
    """Return the first target ref present in a (possibly concatenated) tag."""
    if not ref_tag:
        return None
    for part in ref_tag.split(";"):
        if part.strip() in TARGET_REFS:
            return part.strip()
    return None


def to_ewkt(coords):
    """coords: list of (lon, lat) -> 'SRID=4326;LINESTRING(lon lat, ...)'."""
    pts = ", ".join(f"{lon} {lat}" for lon, lat in coords)
    return f"SRID=4326;LINESTRING({pts})"


def extract_segments(pbf_path):
    """Yield road_segments rows from the .pbf using the osmium 4.x API."""
    rows = []
    skipped_geometry = 0

    # with_locations() resolves node coordinates so each way exposes .nodes
    # with .lon/.lat. We only care about ways here.
    for obj in osmium.FileProcessor(pbf_path).with_locations():
        if not isinstance(obj, osmium.osm.Way):
            continue

        tags = obj.tags
        highway = tags.get("highway")
        if not highway:
            continue

        matched_ref = ref_matches(tags.get("ref"))
        if not matched_ref:
            continue

        coords = []
        valid = True
        for node in obj.nodes:
            if not node.location.valid():
                valid = False
                break
            coords.append((node.location.lon, node.location.lat))

        if not valid or len(coords) < 2:
            skipped_geometry += 1
            continue

        rows.append(
            {
                "state": "KS",
                "road_ref": matched_ref,
                "road_name": tags.get("name"),
                "highway_type": highway,
                "geom": to_ewkt(coords),
            }
        )

    if skipped_geometry:
        print(f"Skipped {skipped_geometry} matching ways with incomplete geometry.")
    return rows


def insert_batches(rows, key):
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        # Minimal response keeps payloads small; PostGIS casts the EWKT text.
        "Prefer": "return=minimal",
    }

    inserted = 0
    for start in range(0, len(rows), BATCH_SIZE):
        batch = rows[start : start + BATCH_SIZE]
        resp = requests.post(REST_ENDPOINT, headers=headers, json=batch, timeout=60)
        if resp.status_code not in (200, 201, 204):
            sys.exit(
                f"Insert failed at rows {start}-{start + len(batch)} "
                f"(HTTP {resp.status_code}): {resp.text[:500]}"
            )
        inserted += len(batch)
        print(f"Inserted {inserted}/{len(rows)}")
    return inserted


def main():
    if not os.path.exists(PBF_PATH):
        sys.exit(f"PBF file not found: {PBF_PATH}")

    key = get_service_key()

    print(f"Reading {PBF_PATH} …")
    rows = extract_segments(PBF_PATH)

    by_ref = {}
    for r in rows:
        by_ref[r["road_ref"]] = by_ref.get(r["road_ref"], 0) + 1
    print(f"Extracted {len(rows)} matching way segments: {by_ref}")

    if not rows:
        print("Nothing to insert.")
        return

    insert_batches(rows, key)
    print("Done.")


if __name__ == "__main__":
    main()
