"""Replay the published test cases against an implementation of the framework and report differences.

    python tools/replay.py --reference                      # self-check of the reference implementation
    python tools/replay.py --api https://<service>          # any service exposing POST /api/recommend (the authors' application)
    python tools/replay.py --api http://127.0.0.1:8010 --report CONFORMANCE.md

Exit code 1 if any case differs. The authors' application is compared on the fields it returns: primary and secondary
species, soil-preparation methods, provenance regions and seedling numbers.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reference"))
import s1_reference as ref  # noqa: E402

METHOD_ID = {"disku arkls": "M1", "rotējošais pacilotājs": "M2", "kausa pacilas": "M3"}
REGION_EN = {"Austrumu": "Eastern", "Centrālais": "Central", "Rietumu": "Western"}
COMPARE = ["primary_species", "secondary_species", "soil_methods", "provenance_primary", "seedlings_to_plant_primary", "total_primary"]


def cases() -> list[dict]:
    with open(ROOT / "tests" / "test_cases.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def from_reference(c: dict) -> dict:
    peat = {"yes": True, "no": False}.get(c["owner_peat_over_30cm"])
    r = ref.recommend(c["site_type"], float(c["lat"]), float(c["lon"]), float(c["area_ha"]), peat, c["agricultural"] == "yes")
    return {k: ("-" if r.get(k) in (None, "") else str(r.get(k))) for k in COMPARE}


def from_api(c: dict, base: str) -> dict:
    import httpx
    body = {"lat": float(c["lat"]), "lon": float(c["lon"]), "area_ha": float(c["area_ha"]), "forest_type_code": c["site_type"],
            "land_category": "LIZ" if c["agricultural"] == "yes" else "Meža zeme", "current_species_code": c["previous_stand_species"]}
    if c["owner_peat_over_30cm"] in ("yes", "no"):
        body["soil_kind"] = "organic" if c["owner_peat_over_30cm"] == "yes" else "mineral"
    rec = httpx.post(f"{base.rstrip('/')}/api/recommend", json=body, timeout=90).json()
    sp = rec.get("species") or []
    if not sp or sp[0]["species_code"] == "?":
        return {k: "-" for k in COMPARE}
    prov = (sp[0].get("provenance_acceptable") or "-").replace(" un ", ", ")
    prov = "; ".join(REGION_EN.get(p.strip(), p.strip()) for p in prov.split(","))
    return {"primary_species": sp[0]["species_code"], "secondary_species": sp[1]["species_code"] if len(sp) > 1 else "-",
            "soil_methods": "; ".join(METHOD_ID.get(m, m) for m in rec["soil_preparation"]),
            "provenance_primary": prov, "seedlings_to_plant_primary": str(sp[0]["seedling_count"]),
            "total_primary": str(sp[0]["seedling_count_with_buffer"])}


def norm(k: str, v: str) -> str:
    return "; ".join(sorted(x.strip() for x in v.split(";"))) if k in ("soil_methods", "provenance_primary") else v


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", action="store_true")
    ap.add_argument("--api")
    ap.add_argument("--report")
    a = ap.parse_args()
    if not (a.reference or a.api):
        ap.error("give --reference or --api URL")
    diffs, lines = 0, []
    for c in cases():
        got = from_reference(c) if a.reference else from_api(c, a.api)
        d = {k: (norm(k, c[k]), norm(k, got[k])) for k in COMPARE if norm(k, c[k]) != norm(k, got[k])}
        diffs += bool(d)
        lines.append((c["test_id"], c["site_type"], d))
        print(c["test_id"], "OK" if not d else f"DIFF {d}")
    print(f"{diffs} of {len(lines)} cases differ")
    if a.report:
        out = ["# Conformance of an implementation to the catalogue (S1 v3.1)", "",
               f"Replayed {len(lines)} test cases against `{'reference' if a.reference else a.api}`; {diffs} differ.", "",
               "| Test | Site type | Differences (expected from S1 → obtained) |", "|---|---|---|"]
        out += [f"| {t} | {s} | {'; '.join(f'**{k}**: {e} → {g}' for k, (e, g) in d.items()) or 'none'} |" for t, s, d in lines]
        Path(a.report).write_text("\n".join(out) + "\n", encoding="utf-8")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
