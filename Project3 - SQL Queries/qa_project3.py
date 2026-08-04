from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
WORK = ROOT / "work"
QUERY_RESULTS = OUTPUTS / "project3_query_results"


def main() -> None:
    audit = json.loads((WORK / "project3_sql_audit.json").read_text(encoding="utf-8"))
    required_files = [
        WORK / "SQL_Queries_Project3.sql",
        WORK / "run_sql_project3.py",
        WORK / "qa_project3.py",
        WORK / "project3_orders.sqlite",
        OUTPUTS / "project3_sql_report.pdf",
        OUTPUTS / "README_Project3.txt",
    ]
    result_files = [QUERY_RESULTS / name for name in audit["result_files"]]

    overall = pd.read_csv(QUERY_RESULTS / "02_overall_summary.csv")
    product = pd.read_csv(QUERY_RESULTS / "03_product_revenue.csv")
    monthly = pd.read_csv(QUERY_RESULTS / "04_monthly_revenue.csv")
    high_value = pd.read_csv(QUERY_RESULTS / "07_high_value_orders.csv")

    checks = {
        "required_files_exist": all(path.exists() and path.stat().st_size > 0 for path in required_files),
        "all_query_result_files_exist": all(path.exists() and path.stat().st_size > 0 for path in result_files),
        "query_count_matches": len(result_files) == audit["query_count"],
        "total_orders_matches": int(overall.loc[0, "TotalOrders"]) == audit["total_orders"],
        "product_summary_nonempty": len(product) > 0 and {"Product", "TotalRevenue"}.issubset(product.columns),
        "monthly_summary_nonempty": len(monthly) > 0 and {"Month", "TotalRevenue"}.issubset(monthly.columns),
        "high_value_orders_match": len(high_value) == audit["high_value_orders"],
        "pdf_readable": len(PdfReader(str(OUTPUTS / "project3_sql_report.pdf")).pages) >= 1,
    }

    failed = [name for name, ok in checks.items() if not ok]
    result = {"status": "PASS" if not failed else "FAIL", "checks": checks, "failed": failed}
    (WORK / "project3_qa_results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
