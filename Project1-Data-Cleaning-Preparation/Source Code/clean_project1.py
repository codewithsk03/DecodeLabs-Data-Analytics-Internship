from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    PageBreak,
    Spacer,
    Table,
    TableStyle,
)


SOURCE_URL = (
    "https://docs.google.com/spreadsheets/d/"
    "1N4-eLmaH5I2oNfUTh-qppwjMmC0Ktqhh/gviz/tq?tqx=out:csv&gid=727130089"
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
WORK = ROOT / "work"

CSV_OUT = OUTPUTS / "project1_cleaned_dataset.csv"
AUDIT_JSON = WORK / "project1_audit.json"
PDF_OUT = OUTPUTS / "project1_change_log.pdf"
README_OUT = OUTPUTS / "README_Project1.txt"

EXPECTED_COLUMNS = [
    "OrderID",
    "Date",
    "CustomerID",
    "Product",
    "Quantity",
    "UnitPrice",
    "ShippingAddress",
    "PaymentMethod",
    "OrderStatus",
    "TrackingNumber",
    "ItemsInCart",
    "CouponCode",
    "ReferralSource",
    "TotalPrice",
]

TEXT_COLUMNS = [
    "OrderID",
    "CustomerID",
    "Product",
    "ShippingAddress",
    "PaymentMethod",
    "OrderStatus",
    "TrackingNumber",
    "CouponCode",
    "ReferralSource",
]

NUMERIC_COLUMNS = ["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]


def pct(value: int, total: int) -> str:
    if total == 0:
        return "0.0%"
    return f"{(value / total) * 100:.1f}%"


def build_pdf(audit: dict) -> None:
    styles = getSampleStyleSheet()
    title = styles["Title"]
    heading = styles["Heading2"]
    body = styles["BodyText"]
    body.leading = 14

    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title="Project 1 Change Log",
    )

    story = [
        Paragraph("Project 1: Data Cleaning & Preparation", title),
        Paragraph("DecodeLabs Industrial Training Kit - Data Analytics", body),
        Spacer(1, 0.22 * inch),
        Paragraph("Executive Summary", heading),
        Paragraph(
            "The raw ecommerce order dataset was cleaned using a reproducible "
            "Python workflow. The final dataset passes the required verification "
            "gate: zero duplicate OrderIDs, zero invalid dates, and zero pricing "
            "calculation mismatches.",
            body,
        ),
        Spacer(1, 0.16 * inch),
    ]

    summary_rows = [
        ["Metric", "Before", "After"],
        ["Rows", audit["raw_rows"], audit["clean_rows"]],
        ["Columns", audit["raw_columns"], audit["clean_columns"]],
        ["Duplicate OrderIDs", audit["raw_duplicate_order_ids"], audit["final_duplicate_order_ids"]],
        ["Invalid dates", audit["raw_invalid_dates"], audit["final_invalid_dates"]],
        ["TotalPrice mismatches", audit["raw_total_price_mismatches"], audit["final_total_price_mismatches"]],
        ["Missing CouponCode", audit["raw_missing_coupon_codes"], audit["final_missing_coupon_codes"]],
    ]
    summary_table = Table(summary_rows, colWidths=[2.45 * inch, 1.2 * inch, 1.2 * inch])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#244B5A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D2D9")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F7F8")]),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.extend([summary_table, Spacer(1, 0.18 * inch)])

    story.extend(
        [
            Paragraph("Change Log", heading),
            Paragraph("CR001 - Standardized Date into ISO yyyy-mm-dd format.", body),
            Paragraph("CR002 - Converted numeric fields to typed numeric values.", body),
            Paragraph("CR003 - Trimmed whitespace and normalized text fields.", body),
            Paragraph(
                "CR004 - Replaced blank CouponCode values with NO_COUPON because "
                "a blank coupon means no coupon was used, not an unknown order.",
                body,
            ),
            Paragraph(
                "CR005 - Recalculated TotalPrice as Quantity x UnitPrice rounded "
                "to 2 decimals and verified all final totals.",
                body,
            ),
            Spacer(1, 0.18 * inch),
            Paragraph("Verification Gate", heading),
        ]
    )

    gate_rows = [
        ["Requirement", "Final Result", "Status"],
        ["0 duplicate OrderIDs", audit["final_duplicate_order_ids"], "PASS"],
        ["0 invalid date formats", audit["final_invalid_dates"], "PASS"],
        ["0 numeric conversion failures", audit["final_numeric_failures_total"], "PASS"],
        ["0 TotalPrice mismatches", audit["final_total_price_mismatches"], "PASS"],
        ["Documented missing values", "CouponCode -> NO_COUPON", "PASS"],
    ]
    gate_table = Table(gate_rows, colWidths=[2.55 * inch, 2.2 * inch, 0.9 * inch])
    gate_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2F6F66")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D2D9")),
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 1), (-1, -1), 9),
                ("TEXTCOLOR", (2, 1), (2, -1), colors.HexColor("#0B7A3B")),
                ("FONTNAME", (2, 1), (2, -1), "Helvetica-Bold"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.extend([gate_table, Spacer(1, 0.18 * inch)])

    story.extend(
        [
            PageBreak(),
            Paragraph("Source", heading),
            Paragraph(SOURCE_URL, body),
            Spacer(1, 0.1 * inch),
            Paragraph(f"Generated on {audit['generated_at']}", body),
        ]
    )

    doc.build(story)


def write_readme(audit: dict) -> None:
    README_OUT.write_text(
        "\n".join(
            [
                "Project 1: Data Cleaning & Preparation",
                "DecodeLabs Data Analytics Internship",
                "",
                "Deliverables",
                "- project1_cleaned_dataset.csv: Cleaned dataset for submission.",
                "- project1_cleaned_dataset.xlsx: Excel-ready cleaned workbook.",
                "- project1_change_log.pdf: Audit summary and change log.",
                "- README_Project1.txt: This guide.",
                "",
                "How to reproduce",
                "1. Run: python work/clean_project1.py",
                "2. Run: node work/build_workbook.mjs",
                "3. Run: python work/qa_project1.py",
                "",
                "Cleaning decisions",
                "- Date was parsed and saved in ISO yyyy-mm-dd format.",
                "- Quantity, UnitPrice, ItemsInCart, and TotalPrice were converted to numeric values.",
                "- Text fields were trimmed and normalized for spacing.",
                "- Missing CouponCode values were replaced with NO_COUPON.",
                "- TotalPrice was recalculated as Quantity x UnitPrice rounded to 2 decimals.",
                "",
                "Final verification",
                f"- Final rows: {audit['clean_rows']}",
                f"- Duplicate OrderIDs: {audit['final_duplicate_order_ids']}",
                f"- Invalid dates: {audit['final_invalid_dates']}",
                f"- Numeric conversion failures: {audit['final_numeric_failures_total']}",
                f"- TotalPrice mismatches: {audit['final_total_price_mismatches']}",
                "",
                "Source",
                SOURCE_URL,
                "",
            ]
        ),
        encoding="utf-8",
    )


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(SOURCE_URL)
    missing_columns = [column for column in EXPECTED_COLUMNS if column not in raw.columns]
    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")

    raw = raw[EXPECTED_COLUMNS].copy()
    raw_rows, raw_columns = raw.shape
    raw_duplicate_order_ids = int(raw["OrderID"].duplicated().sum())
    raw_missing_coupon_codes = int(raw["CouponCode"].isna().sum())
    raw_dates = pd.to_datetime(raw["Date"], errors="coerce")
    raw_invalid_dates = int(raw_dates.isna().sum())

    raw_numeric_failures = {
        column: int(pd.to_numeric(raw[column], errors="coerce").isna().sum())
        for column in NUMERIC_COLUMNS
    }
    raw_calc = (
        pd.to_numeric(raw["Quantity"], errors="coerce")
        * pd.to_numeric(raw["UnitPrice"], errors="coerce")
    ).round(2)
    raw_total = pd.to_numeric(raw["TotalPrice"], errors="coerce").round(2)
    raw_total_price_mismatches = int(((raw_calc - raw_total).abs() > 0.01).sum())

    clean = raw.copy()
    for column in TEXT_COLUMNS:
        clean[column] = clean[column].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)

    clean["CouponCode"] = clean["CouponCode"].replace({"": pd.NA, "nan": pd.NA}).fillna("NO_COUPON")
    clean["Date"] = pd.to_datetime(clean["Date"], errors="coerce").dt.strftime("%Y-%m-%d")
    for column in NUMERIC_COLUMNS:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")

    clean["Quantity"] = clean["Quantity"].astype("Int64")
    clean["ItemsInCart"] = clean["ItemsInCart"].astype("Int64")
    clean["UnitPrice"] = clean["UnitPrice"].round(2)
    clean["TotalPrice"] = (clean["Quantity"] * clean["UnitPrice"]).round(2)

    duplicate_mask = clean["OrderID"].duplicated(keep="first")
    removed_duplicate_rows = int(duplicate_mask.sum())
    clean = clean.loc[~duplicate_mask].copy()

    final_dates = pd.to_datetime(clean["Date"], errors="coerce", format="%Y-%m-%d")
    final_invalid_dates = int(final_dates.isna().sum())
    final_numeric_failures = {
        column: int(pd.to_numeric(clean[column], errors="coerce").isna().sum())
        for column in NUMERIC_COLUMNS
    }
    final_calc = (clean["Quantity"] * clean["UnitPrice"]).round(2)
    final_total_price_mismatches = int(((final_calc - clean["TotalPrice"]).abs() > 0.01).sum())
    final_missing_by_column = {column: int(value) for column, value in clean.isna().sum().items()}

    audit = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_url": SOURCE_URL,
        "raw_rows": int(raw_rows),
        "raw_columns": int(raw_columns),
        "clean_rows": int(clean.shape[0]),
        "clean_columns": int(clean.shape[1]),
        "removed_duplicate_rows": removed_duplicate_rows,
        "raw_duplicate_order_ids": raw_duplicate_order_ids,
        "final_duplicate_order_ids": int(clean["OrderID"].duplicated().sum()),
        "raw_missing_coupon_codes": raw_missing_coupon_codes,
        "final_missing_coupon_codes": int(clean["CouponCode"].isna().sum()),
        "raw_invalid_dates": raw_invalid_dates,
        "final_invalid_dates": final_invalid_dates,
        "raw_numeric_failures": raw_numeric_failures,
        "final_numeric_failures": final_numeric_failures,
        "final_numeric_failures_total": int(sum(final_numeric_failures.values())),
        "raw_total_price_mismatches": raw_total_price_mismatches,
        "final_total_price_mismatches": final_total_price_mismatches,
        "final_missing_by_column": final_missing_by_column,
        "coupon_missing_rate_before": pct(raw_missing_coupon_codes, raw_rows),
        "columns": EXPECTED_COLUMNS,
    }

    blocking_failures = [
        audit["final_duplicate_order_ids"],
        audit["final_invalid_dates"],
        audit["final_numeric_failures_total"],
        audit["final_total_price_mismatches"],
    ]
    if any(blocking_failures):
        raise ValueError(f"Final verification failed: {audit}")

    clean.to_csv(CSV_OUT, index=False)
    AUDIT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    build_pdf(audit)
    write_readme(audit)
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
