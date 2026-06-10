"""Verify the ORS HGV route matches permit #26041398's expected road sequence.

Permit expected flow: I-70 -> US-77 -> US-24 -> US-75 -> US-36
(Origin: I-70 CO Line -> Destination: US-36 MO Line, permit total 491.92 mi)

Calls ORS HGV with the current map.js WAYPOINTS + full load restrictions,
extracts the road sequence the route actually follows, and checks it against
the permit. Prints a PASS/FAIL verdict.

Run:  python verify_final_route.py
Deps: pip install requests
"""

import re
import requests

ORS_URL = "https://api.openrouteservice.org/v2/directions/driving-hgv/geojson"
ORS_API_KEY = (
    "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjgwZTgxMWJmM2JlODRh"
    "OTdhZmYwY2IzNmU5MDJkOGExIiwiaCI6Im11cm11cjY0In0="
)

# Current 7 waypoints from js/map.js, in route order.
WAYPOINTS = [
    [-101.735, 39.328],          # I-70 CO Line (origin)
    [-96.8662069, 38.999422],    # Exit 295 (I-70/US-77)
    [-96.8610818, 38.9986441],   # US-77 South entry
    [-96.7556339, 39.298402],    # US-77 North (Tuttle Creek to US-24)
    [-95.7479706, 39.4548618],   # US-24 / US-75 junction
    [-95.736, 39.841],           # US-75 / US-36 junction
    [-94.855, 39.748],           # US-36 MO Line (destination)
]

RESTRICTIONS = {
    "height": 4.65,
    "width": 4.47,
    "weight": 65.3,
    "axleload": 11.5,
    "hazmat": False,
}

# Expected permit road sequence, with the ref token used to detect each.
EXPECTED = ["I 70", "US 77", "US 24", "US 75", "US 36"]
PERMIT_MILES = 491.92
TOLERANCE_PCT = 5.0

OK = "[OK]"
NO = "[MISSING]"


def fetch_route():
    body = {
        "coordinates": WAYPOINTS,
        "options": {"profile_params": {"restrictions": RESTRICTIONS}},
        "instructions": True,
    }
    resp = requests.post(
        ORS_URL,
        headers={"Authorization": ORS_API_KEY, "Content-Type": "application/json"},
        json=body,
        timeout=60,
    )
    data = resp.json()
    if "error" in data:
        raise SystemExit(f"ORS error: {data['error'].get('message', data['error'])}")
    if not data.get("features"):
        raise SystemExit("ORS returned no route.")
    return data["features"][0]


def step_tokens(step):
    """Return the set of highway ref tokens mentioned in a step's name/ref.

    ORS puts refs inside the name string (e.g. "...Highway, I 70, US 24") and
    sometimes in a separate `ref` field. Normalise to tokens like "US 77".
    """
    text = " ".join(filter(None, [step.get("name", ""), step.get("ref", "")]))
    # Match patterns like "US 77", "I 70", "KS 18", "K 99".
    return set(re.findall(r"\b(?:I|US|KS|K)\s?\d+\b", text.replace("-", " ")))


def normalize(tok):
    """Normalise 'US-77'/'US 77' -> 'US 77'."""
    return re.sub(r"\s+", " ", tok.replace("-", " ")).strip()


def build_sequence(feature):
    """Ordered, de-duped list of highway refs the route travels on."""
    seq = []
    for seg in feature["properties"].get("segments", []):
        for step in seg.get("steps", []):
            toks = sorted(normalize(t) for t in step_tokens(step))
            for tok in toks:
                if not seq or seq[-1] != tok:
                    seq.append(tok)
    # Collapse immediate repeats once more across step boundaries.
    collapsed = []
    for tok in seq:
        if not collapsed or collapsed[-1] != tok:
            collapsed.append(tok)
    return collapsed


def expected_in_order(sequence):
    """True if all EXPECTED roads appear in `sequence` in the expected order."""
    idx = 0
    for road in sequence:
        if idx < len(EXPECTED) and road == EXPECTED[idx]:
            idx += 1
    return idx == len(EXPECTED)


def main():
    feature = fetch_route()
    props = feature["properties"]
    ors_miles = props["summary"]["distance"] / 1609.344

    sequence = build_sequence(feature)
    present = [r for r in EXPECTED if r in sequence]
    missing = [r for r in EXPECTED if r not in sequence]
    unexpected = [r for r in sequence if r not in EXPECTED]

    print("=" * 60)
    print("ROUTE VERIFICATION - Permit #26041398")
    print("=" * 60)

    print("\nExpected roads:")
    for road in EXPECTED:
        mark = OK if road in sequence else NO
        print(f"  {mark} {road}")

    print("\nActual route sequence:")
    print("  " + " -> ".join(sequence) if sequence else "  (none extracted)")

    if unexpected:
        print("\nUnexpected roads (possible detours/loops):")
        for road in unexpected:
            print(f"  [FLAG] {road}")
    else:
        print("\nUnexpected roads: none")

    diff = ors_miles - PERMIT_MILES
    diff_pct = (diff / PERMIT_MILES) * 100
    print("\nDistance comparison:")
    print(f"  ORS route : {ors_miles:.1f} mi")
    print(f"  Permit    : {PERMIT_MILES:.2f} mi")
    print(f"  Difference: {diff:+.1f} mi ({diff_pct:+.1f}%)")

    # Verdict.
    order_ok = expected_in_order(sequence)
    dist_ok = abs(diff_pct) <= TOLERANCE_PCT

    print("\n" + "=" * 60)
    reasons = []
    if missing:
        reasons.append(f"missing roads: {', '.join(missing)}")
    if not order_ok and not missing:
        reasons.append("expected roads present but out of order")
    if not dist_ok:
        reasons.append(
            f"distance off by {abs(diff_pct):.1f}% (> {TOLERANCE_PCT:.0f}%)"
        )

    if not missing and order_ok and dist_ok:
        print("VERDICT: PASS")
    else:
        print("VERDICT: FAIL")
        for r in reasons:
            print(f"  - {r}")
        if unexpected:
            print(f"  - note: unexpected roads on route: {', '.join(unexpected)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
