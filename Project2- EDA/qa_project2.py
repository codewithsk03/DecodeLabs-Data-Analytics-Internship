from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
WORK = ROOT / "work"


def main() -> None:
    audit = json.loads((WORK / "project2_eda_audit.json").read_text(encoding="utf-8"))
    required = [
        OUTPUTS / "project2_eda_workbook.xlsx",
        OUTPUTS / "project2_eda_report.pdf",
        OUTPUTS / "project2_eda_summary.csv",
        OUTPUTS / "project2_monthly_trends.csv",
        OUTPUTS / "project2_product_summary.csv",
        OUTPUTS / "project2_outliers.csv",
        OUTPUTS / "README_Project2.txt",
    ]
    stats = pd.read_csv(OUTPUTS / "project2_eda_summary.csv")
    monthly = pd.read_csv(OUTPUTS / "project2_monthly_trends.csv")
    product = pd.read_csv(OUTPUTS / "project2_product_summary.csv")
    outliers = pd.read_csv(OUTPUTS / "project2_outliers.csv")

    checks = {
        "all_required_files_exist": all(path.exists() and path.stat().st_size > 0 for path in required),
        "stats_has_required_numeric_columns": set(["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]).issubset(set(stats["Column"])),
        "monthly_trend_nonempty": len(monthly) > 0 and {"Month", "Orders", "Revenue"}.issubset(monthly.columns),
        "product_summary_nonempty": len(product) > 0 and {"Product", "Orders", "Revenue"}.issubset(product.columns),
        "outlier_count_matches_audit": len(outliers) == audit["total_price_outlier_count"],
        "total_orders_positive": audit["total_orders"] > 0,
        "total_revenue_positive": audit["total_revenue"] > 0,
        "pdf_readable": len(PdfReader(str(OUTPUTS / "project2_eda_report.pdf")).pages) >= 1,
    }
    failed = [name for name, ok in checks.items() if not ok]
    result = {"status": "PASS" if not failed else "FAIL", "checks": checks, "failed": failed}
    (WORK / "project2_qa_results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
