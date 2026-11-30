"""Build tests/test_cases.csv: inputs written here, expected outputs computed by reference/s1_reference.py (i.e. from S1).

    python tools/build_test_cases.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reference"))
import s1_reference as ref  # noqa: E402

W, C, E_SPRUCE, E_OTHER = (56.6, 22.0), (56.9, 25.5), (56.9, 27.9), (56.9, 26.0)   # (lat, lon) inside the published regions
# id, description, site type, previous stand species (information only), (lat, lon), area ha, owner peat > 30 cm, agricultural
CASES = [
    ("TC-01", "Legal pine type, dry mineral, Western region", "Sl", "P", W, 1.5, None, False),
    ("TC-02", "Legal pine type; previous spruce does not change the species", "Ln", "E", E_OTHER, 2.0, None, False),
    ("TC-03", "Legal pine type, waterlogged mineral", "Gs", "P", W, 1.2, None, False),
    ("TC-04", "Legal pine type, periodically waterlogged organic", "Kv", "P", E_OTHER, 0.8, True, False),
    ("TC-05", "Legal pine type, waterlogged mineral (Mrs)", "Mrs", "P", E_OTHER, 1.0, None, False),
    ("TC-06", "Legal pine type, dry mineral (Av)", "Av", "P", W, 1.0, None, False),
    ("TC-07", "Single candidate (spruce); previous birch", "Vr", "B", W, 1.0, None, False),
    ("TC-08", "Single candidate (spruce), Central region", "Gr", "E", C, 1.0, None, False),
    ("TC-09", "Two candidates, pine primary", "Dm", "P", W, 1.0, None, False),
    ("TC-10", "Two candidates on a drained mineral soil", "As", "E", E_OTHER, 1.0, None, False),
    ("TC-11", "Two candidates, drained peat; previous grey alder (not a candidate)", "Ks", "Ba", E_OTHER, 0.5, None, False),
    ("TC-12", "Spruce primary, black alder secondary (no provenance restriction)", "Ap", "Ba", C, 1.0, None, False),
    ("TC-13", "Spruce and black alder on drained peat", "Kp", "Ma", W, 1.0, None, False),
    ("TC-14", "Previous stand equals the secondary species: order is fixed", "Dms", "B", W, 1.0, None, False),
    ("TC-15", "Worked example of the manuscript (Figure 4): previous grey alder", "Vrs", "Ba", C, 2.83, False, False),
    ("TC-16", "Previous stand equals the primary species", "Vrs", "E", C, 1.0, None, False),
    ("TC-17", "Single candidate birch", "Grs", "B", E_OTHER, 0.75, None, False),
    ("TC-18", "Single candidate pine on waterlogged organic soil", "Pv", "P", W, 1.0, None, False),
    ("TC-19", "Pine primary, birch secondary on waterlogged organic soil", "Nd", "B", E_OTHER, 1.0, None, False),
    ("TC-20", "Birch primary, black alder secondary", "Db", "B", C, 0.4, None, False),
    ("TC-21", "Black alder only: no provenance restriction", "Lk", "Ma", C, 1.0, None, False),
    ("TC-22", "Owner reports peat > 30 cm on a mineral type: warning, organic methods", "Vr", "E", W, 1.0, True, False),
    ("TC-23", "Owner reports peat <= 30 cm on a bog type: warning, mineral methods", "Pv", "P", W, 1.0, False, False),
    ("TC-24", "Owner's answer matches the default substrate: no warning", "Dm", "P", W, 1.0, False, False),
    ("TC-25", "Agricultural land: no recommendation", "Dm", "-", W, 1.0, None, True),
    ("TC-26", "Rounding: ROUNDUP applied to seedlings and reserve separately", "Sl", "P", W, 0.333, None, False),
]
COLUMNS = ["test_id", "description", "site_type", "previous_stand_species", "lat", "lon", "area_ha", "owner_peat_over_30cm",
           "agricultural", "status", "warning", "primary_species", "secondary_species", "species_status", "moisture_regime",
           "substrate", "soil_methods", "soil_status", "region_primary", "provenance_primary", "material_primary",
           "legal_min_primary", "reserve_per_ha_primary", "seedlings_to_plant_primary", "reserve_primary", "total_primary",
           "region_secondary", "provenance_secondary", "material_secondary", "legal_min_secondary",
           "reserve_per_ha_secondary", "seedlings_to_plant_secondary", "reserve_secondary", "total_secondary", "rules_tested"]


def rules_tested(site: str, r: dict, peat, agri: bool) -> str:
    if agri:
        return "SC-01"
    ids = ["IN-01", "AR-01", "DQ-01", "L3-01", "L3-03", "L3-04", "DN-01", "DN-02", "PM-01"]
    if ref.T1[site]["pine_required_by_law"] == "yes":
        ids += ["L1-01", "L1-02"]
    else:
        ids += ["L2-01", "L2-02", "L2-04"] + (["L2-03"] if r["secondary_species"] else [])
    species = {r["primary_species"], r["secondary_species"]}
    if "Ma" in species:
        ids.append("PR-02")
    if species & {"P", "E", "B"}:
        ids.append("PR-01")
    if peat is not None:
        ids += ["L3-02"] + (["DQ-05"] if r["warning"] else [])
    return ", ".join(ids)


def main() -> None:
    rows = []
    for tid, desc, site, prev, (lat, lon), area, peat, agri in CASES:
        r = ref.recommend(site, lat, lon, area, peat, agri)
        row = {"test_id": tid, "description": desc, "site_type": site, "previous_stand_species": prev, "lat": lat, "lon": lon,
               "area_ha": area, "owner_peat_over_30cm": "-" if peat is None else ("yes" if peat else "no"),
               "agricultural": "yes" if agri else "no", **r}
        row["rules_tested"] = rules_tested(site, r, peat, agri)
        rows.append({c: ("-" if row.get(c) in (None, "") else row.get(c)) for c in COLUMNS})
    with open(ROOT / "tests" / "test_cases.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "test cases written")


if __name__ == "__main__":
    main()
