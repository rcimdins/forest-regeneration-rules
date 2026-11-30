"""Sanity tests of the reference implementation (run: python -m pytest)."""
import csv
import inspect
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reference"))
import s1_reference as ref  # noqa: E402


def test_manuscript_worked_example_figure_4():
    r = ref.recommend("Vrs", 56.9, 25.5, 2.83, owner_peat_over_30cm=False)
    assert (r["primary_species"], r["secondary_species"]) == ("E", "B")
    assert (r["seedlings_to_plant_primary"], r["reserve_primary"], r["total_primary"]) == (4245, 1132, 5377)
    assert r["soil_methods"] == "M1; M2; M3" and r["provenance_primary"] == "Central; Eastern"


def test_species_order_ignores_the_previous_stand_and_there_is_no_price_input():
    assert ref.recommend("Dms", 56.6, 22.0, 1.0)["primary_species"] == "P"      # L2-03: fixed order
    assert set(inspect.signature(ref.recommend).parameters) == {"site_type", "lat", "lon", "area_ha", "owner_peat_over_30cm", "agricultural"}


def test_peat_answer_sets_the_substrate_and_warns_on_mismatch():
    r = ref.recommend("Vr", 56.6, 22.0, 1, True)
    assert r["warning"] and r["soil_methods"] == "M1"
    assert ref.recommend("Dm", 56.6, 22.0, 1, False)["warning"] is None


def test_agricultural_land_gets_no_recommendation():
    assert ref.recommend("Dm", 56.6, 22.0, 1, agricultural=True) == {"status": "professional assessment required"}


def test_published_test_cases_are_what_the_reference_produces():
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "replay.py"), "--reference"], capture_output=True)
    assert done.returncode == 0, done.stdout.decode()
    assert len(list(csv.DictReader(open(ROOT / "tests" / "test_cases.csv", encoding="utf-8")))) == 26
