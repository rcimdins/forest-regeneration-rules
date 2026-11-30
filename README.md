# Rule catalogue and test cases of a rule-based forest regeneration decision-support framework (Latvia)

Open materials accompanying the manuscript *Public Geospatial Data for Forest Regeneration Planning in Latvia:
Development and Evaluation of a Rule-Based Decision-Support Framework* (Cimdins & Lazdina, Forests, submitted; manuscript
forests-4695270). DOI of this repository: **[to fill — Zenodo]**.

The framework turns the forest site type recorded in the Forest State Register (MVR), the location and the area of a
compartment into a regeneration recommendation: tree species, soil-preparation methods, admissible provenance regions and
planting-material categories, and the number of seedlings. This repository contains everything needed to **inspect and
verify the rules** — the full rule catalogue, the reference tables, the provenance-region geometries and test cases with
expected outputs — and a small reference implementation that computes the expected outputs from the catalogue alone.
The application code of the authors (web interface, ordering and payment modules) is **not** part of this repository.

## Contents

| Path | What it is | Licence |
|---|---|---|
| `catalogue/Supplementary_Table_S1_v3.1.xlsx` | **Supplementary Table S1**, the master: workflow, 26 rules (condition, output, rule type, source), site types, candidate species, soil-preparation matrix, planting density, species and provenance data, data sources | CC BY 4.0 |
| `catalogue/csv/`, `catalogue/rules-catalogue-v3.1.json` | the same tables as CSV (one file per sheet) and as one JSON file | CC BY 4.0 |
| `geodata/provenance_{P,E,B}.geojson` | provenance regions (Reg. 308 p. 39) for Scots pine, Norway spruce and birch | CC BY 4.0 |
| `tests/test_cases.csv` | 26 test cases: inputs and expected outputs **computed from S1** | CC BY 4.0 |
| `reference/s1_reference.py` | reference implementation of the rules; reads only the tables and geometries above (standard library only) | MIT |
| `tools/` | export of the workbook to CSV/JSON, builder of the test cases, replay tool | MIT |
| `CONFORMANCE.md` | result of replaying the test cases against the authors' application (see Status) | CC BY 4.0 |

## Reproduce

```bash
pip install -r requirements.txt
python tools/export_catalogue.py          # workbook -> csv/ and json
python tools/build_test_cases.py          # recompute expected outputs from the catalogue
python tools/replay.py --reference        # reference implementation reproduces all 26 cases
python -m pytest                          # sanity tests (includes the manuscript's worked example, Figure 4)
python tools/replay.py --api https://<service> --report CONFORMANCE.md   # compare an implementation with the catalogue
```

The worked example of the manuscript (Figure 4: site type Vrs, 2.83 ha, previous grey alder) is test case TC-15:
spruce primary, birch secondary, methods M1–M3, 4245 seedlings to plant + 1132 reserve = 5377.

## How the outputs follow from the catalogue

Species, soil methods, density and provenance are looked up in T1 (site types), T3 (soil preparation), T4 (density: legal
minimum + reserve) and T5 (species, regions, material categories). The previous stand's species is for information only
(rule L2-03), and nursery stock, availability and prices are not inputs to any rule (rule OR-01): the reference
implementation has no such parameters, and a test checks its signature.

## Status — read before citing a version

* The catalogue (S1 v3.1) is the specification. Expected outputs in `tests/test_cases.csv` follow from it.
* `CONFORMANCE.md` compares the authors' application with the catalogue. **[Status at the time of release: to be filled
  after the application has been aligned with S1 v3.1.]** Differences found earlier concern the seedling numbers (the
  application used a different density model), the order of species when the previous stand matches a candidate, the
  moisture regime of some drained types, and the provenance rule for black alder.
* Cells marked **[to fill]** in S1 (data download date and terms of use of datasets, T7) must be completed by the authors.
* The provenance geometries are coarse polylines through the features named in the regulation; they must be confirmed
  by the authors as the digitisation used in the paper.

## Citation, versioning, licences

See `CITATION.cff` and `CHANGELOG.md`. The catalogue, tables, geodata and test cases are CC BY 4.0
(`LICENSE-CC-BY-4.0.txt`); the scripts and the reference implementation are MIT (`LICENSE`). Both are **proposed** and
must be confirmed by SIA CMD and LVMI "Silava" before release. Source datasets keep their own licences (MVR, protected
areas: CC0; OpenStreetMap: ODbL).
