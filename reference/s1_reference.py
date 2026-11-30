"""Reference implementation of the rules in Supplementary Table S1 (catalogue version 3.1).

It reads ONLY the published tables (catalogue/csv/T1, T3, T5) and the published provenance geometries (geodata/), so the
expected outputs in tests/test_cases.csv follow from the catalogue and nothing else. Any other implementation of the
framework (such as the authors' application) can be compared with it using tools/replay.py.

Standard library only. Rule identifiers in comments refer to sheet "Rules".
"""
from __future__ import annotations

import csv
import json
import math
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _csv(name: str) -> list[dict]:
    with open(ROOT / "catalogue" / "csv" / f"{name}.csv", encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if (r.get(next(iter(r))) or "").strip()]


T1 = {r["site_type"]: r for r in _csv("T1_SiteTypes")}
T3 = {(r["moisture_regime"], r["substrate"]): r for r in _csv("T3_SoilPrep")}
T5 = {r["code"]: r for r in _csv("T5_Species") if r["code"] in ("P", "E", "B", "Ma")}
GEO = {c: json.loads((ROOT / "geodata" / f"provenance_{c}.geojson").read_text(encoding="utf-8")) for c in "PEB"}


def _in_ring(lon: float, lat: float, ring: list) -> bool:
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def region_of(species: str, lon: float, lat: float) -> str | None:
    """PR-01: the provenance region (Western / Central / Eastern) containing the point; None for black alder (PR-02)."""
    if species not in GEO:
        return None
    for feat in GEO[species]["features"]:
        g = feat["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        if any(_in_ring(lon, lat, p[0]) for p in polys):
            return feat["properties"]["region"]
    return None


def admissible_regions(species: str, region: str | None) -> str:
    """PR-01 / PR-02: the region containing the area and all regions east of it."""
    if species == "Ma":
        return "no restriction"
    names = [f["properties"]["region"] for f in GEO[species]["features"]]      # west -> east
    return "; ".join(names[names.index(region):]) if region in names else "outside regions"


def _roundup(x: Decimal) -> int:
    return int(math.ceil(x))


def seedlings(species: str, site_type: str, area_ha: float) -> dict:
    """DN-01, DN-02: seedlings to plant = ROUNDUP(legal minimum x area); reserve = ROUNDUP(reserve x area); total = sum."""
    a = Decimal(str(area_ha))
    legal = int(T5[species]["legal_min_established_per_ha"])
    reserve = int(T1[site_type]["reserve_per_ha"])
    plant, res = _roundup(a * legal), _roundup(a * reserve)
    return {"legal_min_per_ha": legal, "reserve_per_ha": reserve, "density_per_ha": legal + reserve,
            "seedlings_to_plant": plant, "reserve": res, "total": plant + res}


def recommend(site_type: str, lat: float, lon: float, area_ha: float,
              owner_peat_over_30cm: bool | None = None, agricultural: bool = False) -> dict:
    t1 = T1[site_type]
    if agricultural:                                                               # SC-01
        return {"status": "professional assessment required"}
    out: dict = {"status": "recommendation"}

    # L1-01 / L1-02 (legal pine types) and L2-01..L2-04 (candidates from T1/T2)
    primary = t1["primary_species"]
    secondary = None if t1["secondary_species"] in ("-", "") else t1["secondary_species"]
    out.update(primary_species=primary, secondary_species=secondary,
               species_status="primary + secondary" if secondary else "determined")

    # L3-01 .. L3-04 (soil preparation) and DQ-05 (warning)
    substrate = t1["default_substrate"]
    out["warning"] = None
    if owner_peat_over_30cm is not None:
        answered = "organic" if owner_peat_over_30cm else "mineral"
        if answered != substrate:
            out["warning"] = "check the soil and the forest site type before planting"
        substrate = answered
    t3 = T3[(t1["moisture_regime"], substrate)]
    out.update(moisture_regime=t1["moisture_regime"], substrate=substrate,
               soil_methods=t3["methods"], soil_status=t3["output_status"])

    # PR-01 / PR-02 (provenance), PM-01 (material categories), DN-01 / DN-02 (seedlings)
    for role, sp in (("primary", primary), ("secondary", secondary)):
        if not sp:
            continue
        region = region_of(sp, lon, lat)
        out[f"region_{role}"] = region or "-"
        out[f"provenance_{role}"] = admissible_regions(sp, region)
        out[f"material_{role}"] = T5[sp]["material_categories"]
        n = seedlings(sp, site_type, area_ha)
        out[f"legal_min_{role}"], out[f"reserve_per_ha_{role}"] = n["legal_min_per_ha"], n["reserve_per_ha"]
        out[f"seedlings_to_plant_{role}"], out[f"reserve_{role}"], out[f"total_{role}"] = n["seedlings_to_plant"], n["reserve"], n["total"]
    return out
