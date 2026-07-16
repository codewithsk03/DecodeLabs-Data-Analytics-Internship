from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from PyPDF2 import PdfReader


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
WORK = ROOT / "work"

CSV_PATH = OUTPUTS / "project1_cleaned_dataset.csv"
XLSX_PATH = OUTPUTS / "project1_cleaned_dataset.xlsx"
PDF_PATH = OUTPUTS / "project1_change_log.pdf"
README_PATH = OUTPUTS / "README_Project1.txt"
AUDIT_PATH = WORK / "project1_audit.json"


def main() -> None:
    audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
    df = pd.read_csv(CSV_PATH)

    checks = {
        "csv_exists": CSV_PATH.exists(),
        "xlsx_exists": XLSX_PATH.exists(),
        "pdf_exists": PDF_PATH.exists(),
        "readme_exists": README_PATH.exists(),
        "row_count": int(len(df)) == audit["clean_rows"],
        "column_count": int(len(df.columns)) == audit["clean_columns"],
        "duplicate_order_ids": int(df["OrderID"].duplicated().sum()) == 0,
        "invalid_dates": int(pd.to_datetime(df["Date"], errors="coerce", format="%Y-%m-%d").isna().sum()) == 0,
        "missing_coupon_codes": int(df["CouponCode"].isna().sum()) == 0,
        "missing_values_total": int(df.isna().sum().sum()) == 0,
        "numeric_failures": int(
            sum(
                pd.to_numeric(df[column], errors="coerce").isna().sum()
                for column in ["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]
            )
        )
        == 0,
        "total_price_mismatches": int(
            (
                (
                    pd.to_numeric(df["Quantity"], errors="coerce")
                    * pd.to_numeric(df["UnitPrice"], errors="coerce")
                ).round(2)
                - pd.to_numeric(df["TotalPrice"], errors="coerce").round(2)
            ).abs()
            .gt(0.01)
            .sum()
        )
        == 0,
        "xlsx_size_nonzero": XLSX_PATH.stat().st_size > 0,
        "pdf_size_nonzero": PDF_PATH.stat().st_size > 0,
        "pdf_pages": len(PdfReader(str(PDF_PATH)).pages) >= 1,
    }

    failed = [name for name, passed in checks.items() if not passed]
    result = {"status": "PASS" if not failed else "FAIL", "checks": checks, "failed": failed}
    (WORK / "project1_qa_results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
