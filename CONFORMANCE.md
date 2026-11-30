# Conformance of an implementation to the catalogue (S1 v3.1)

Replayed 26 test cases against `http://127.0.0.1:8010`; 25 differ.

| Test | Site type | Differences (expected from S1 → obtained) |
|---|---|---|
| TC-01 | Sl | **seedlings_to_plant_primary**: 3000 → 4650; **total_primary**: 3300 → 5150 |
| TC-02 | Ln | **seedlings_to_plant_primary**: 4000 → 6200; **total_primary**: 4400 → 6850 |
| TC-03 | Gs | **soil_methods**: M2; M3 → M1; M2; M3; **seedlings_to_plant_primary**: 2400 → 3720; **total_primary**: 2640 → 4100 |
| TC-04 | Kv | **soil_methods**: M1; M3 → M1; **seedlings_to_plant_primary**: 1600 → 2480; **total_primary**: 1760 → 2750 |
| TC-05 | Mrs | **seedlings_to_plant_primary**: 2000 → 3100; **total_primary**: 2200 → 3450 |
| TC-06 | Av | **seedlings_to_plant_primary**: 2000 → 3100; **total_primary**: 2200 → 3450 |
| TC-07 | Vr | **seedlings_to_plant_primary**: 1500 → 2100; **total_primary**: 1900 → 2350 |
| TC-08 | Gr | **seedlings_to_plant_primary**: 1500 → 2100; **total_primary**: 1900 → 2350 |
| TC-09 | Dm | **seedlings_to_plant_primary**: 2000 → 3100; **total_primary**: 2400 → 3450 |
| TC-10 | As | **primary_species**: P → E; **secondary_species**: E → P; **provenance_primary**: Eastern → Central; Eastern; **seedlings_to_plant_primary**: 2000 → 2100; **total_primary**: 2400 → 2350 |
| TC-11 | Ks | **soil_methods**: M1; M3 → M1; **seedlings_to_plant_primary**: 1000 → 1550; **total_primary**: 1200 → 1750 |
| TC-12 | Ap | **soil_methods**: M1; M2; M3 → M1; M2; **seedlings_to_plant_primary**: 1500 → 2100; **total_primary**: 1900 → 2350 |
| TC-13 | Kp | **primary_species**: E → Ma; **secondary_species**: Ma → E; **soil_methods**: M1; M3 → M1; **provenance_primary**: Central; Eastern; Western → Eastern; Western; **seedlings_to_plant_primary**: 1500 → 2100; **total_primary**: 1900 → 2350 |
| TC-14 | Dms | **primary_species**: P → B; **secondary_species**: B → P; **seedlings_to_plant_primary**: 2000 → 2100; **total_primary**: 2400 → 2350 |
| TC-15 | Vrs | **seedlings_to_plant_primary**: 4245 → 5943; **total_primary**: 5377 → 6550 |
| TC-16 | Vrs | **seedlings_to_plant_primary**: 1500 → 2100; **total_primary**: 1900 → 2350 |
| TC-17 | Grs | **seedlings_to_plant_primary**: 1125 → 1575; **total_primary**: 1425 → 1750 |
| TC-18 | Pv | **seedlings_to_plant_primary**: 2000 → 3100; **total_primary**: 2200 → 3450 |
| TC-19 | Nd | **primary_species**: P → B; **secondary_species**: B → P; **seedlings_to_plant_primary**: 2000 → 2100; **total_primary**: 2400 → 2350 |
| TC-20 | Db | **primary_species**: Ma → B; **secondary_species**: B → Ma; **provenance_primary**: no restriction → Eastern; **seedlings_to_plant_primary**: 600 → 840; **total_primary**: 760 → 950 |
| TC-21 | Lk | **provenance_primary**: no restriction → Eastern; **seedlings_to_plant_primary**: 1500 → 2100; **total_primary**: 1900 → 2350 |
| TC-22 | Vr | **seedlings_to_plant_primary**: 1500 → 2100; **total_primary**: 1900 → 2350 |
| TC-23 | Pv | **seedlings_to_plant_primary**: 2000 → 3100; **total_primary**: 2200 → 3450 |
| TC-24 | Dm | **seedlings_to_plant_primary**: 2000 → 3100; **total_primary**: 2400 → 3450 |
| TC-25 | Dm | none |
| TC-26 | Sl | **seedlings_to_plant_primary**: 666 → 1033; **total_primary**: 733 → 1150 |
