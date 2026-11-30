"""Export the catalogue workbook (Supplementary Table S1) to CSV (one file per sheet) and one JSON file.

    python tools/export_catalogue.py

The workbook is the master; the CSV/JSON files are generated from it so that the rules and tables can be read
without Excel. Cached formula values are used (the workbook was saved by Excel).
"""
import csv
import json
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "catalogue" / "Supplementary_Table_S1_v3.1.xlsx"


def main() -> None:
    wb = load_workbook(XLSX, data_only=True)
    csv_dir = ROOT / "catalogue" / "csv"
    csv_dir.mkdir(exist_ok=True)
    tables = {}
    for ws in wb.worksheets:
        rows = [["" if c is None else c for c in r] for r in ws.iter_rows(values_only=True)]
        while rows and not any(str(c).strip() for c in rows[-1]):
            rows.pop()
        with open(csv_dir / f"{ws.title}.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(rows)
        if ws.title not in ("README", "Fig2_DecisionTree") and rows:
            head = [str(h) for h in rows[0]]
            tables[ws.title] = [dict(zip(head, r)) for r in rows[1:] if r and str(r[0]).strip()]
    (ROOT / "catalogue" / "rules-catalogue-v3.1.json").write_text(
        json.dumps({"catalogue_version": "3.1", "tables": tables}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("sheets:", ", ".join(ws.title for ws in wb.worksheets))


if __name__ == "__main__":
    main()
