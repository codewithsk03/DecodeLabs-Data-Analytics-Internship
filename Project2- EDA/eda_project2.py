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
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
WORK = ROOT / "work"

INPUT_CSV = OUTPUTS / "project1_cleaned_dataset.csv"
SUMMARY_CSV = OUTPUTS / "project2_eda_summary.csv"
MONTHLY_CSV = OUTPUTS / "project2_monthly_trends.csv"
PRODUCT_CSV = OUTPUTS / "project2_product_summary.csv"
OUTLIERS_CSV = OUTPUTS / "project2_outliers.csv"
REPORT_PDF = OUTPUTS / "project2_eda_report.pdf"
README_OUT = OUTPUTS / "README_Project2.txt"
AUDIT_JSON = WORK / "project2_eda_audit.json"


def money(value: float) -> str:
    return f"{value:,.2f}"


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def build_pdf(audit: dict, stats: pd.DataFrame, monthly: pd.DataFrame, product: pd.DataFrame) -> None:
    styles = getSampleStyleSheet()
    title = styles["Title"]
    heading = styles["Heading2"]
    body = styles["BodyText"]
    body.leading = 14

    doc = SimpleDocTemplate(
        str(REPORT_PDF),
        pagesize=A4,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title="Project 2 EDA Report",
    )

    story = [
        Paragraph("Project 2: Exploratory Data Analysis", title),
        Paragraph("DecodeLabs Data Analytics Internship - Week 2", body),
        Spacer(1, 0.2 * inch),
        Paragraph("Objective", heading),
        Paragraph(
            "Analyze the cleaned ecommerce orders dataset to understand basic statistics, "
            "patterns, trends, distributions, and outliers.",
            body,
        ),
        Spacer(1, 0.16 * inch),
        Paragraph("Executive Summary", heading),
    ]

    summary_rows = [
        ["Metric", "Value"],
        ["Total Orders", audit["total_orders"]],
        ["Total Revenue", money(audit["total_revenue"])],
        ["Average Order Value", money(audit["average_order_value"])],
        ["Median Order Value", money(audit["median_order_value"])],
        ["Top Product by Revenue", audit["top_product_by_revenue"]],
        ["Highest Revenue Month", audit["highest_revenue_month"]],
        ["TotalPrice Outliers", audit["total_price_outlier_count"]],
    ]
    summary_table = Table(summary_rows, colWidths=[2.45 * inch, 2.3 * inch])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#244B5A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D2D9")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F7F8")]),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.extend([summary_table, Spacer(1, 0.18 * inch)])

    story.extend([Paragraph("Basic Statistics", heading)])
    stat_rows = [["Column", "Count", "Mean", "Median", "Min", "Max"]]
    for _, row in stats.iterrows():
        stat_rows.append(
            [
                row["Column"],
                int(row["Count"]),
                money(row["Mean"]),
                money(row["Median"]),
                money(row["Min"]),
                money(row["Max"]),
            ]
        )
    stat_table = Table(stat_rows, colWidths=[1.2 * inch, 0.75 * inch, 0.9 * inch, 0.9 * inch, 0.9 * inch, 0.9 * inch])
    stat_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2F6F66")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D2D9")),
            ]
        )
    )
    story.extend([stat_table, Spacer(1, 0.18 * inch)])

    story.extend([Paragraph("Key Observations", heading)])
    for insight in audit["insights"]:
        story.append(Paragraph(f"- {insight}", body))

    story.extend([Spacer(1, 0.18 * inch), Paragraph("Top 5 Products by Revenue", heading)])
    product_rows = [["Product", "Orders", "Revenue", "Average Order Value"]]
    for _, row in product.head(5).iterrows():
        product_rows.append(
            [
                row["Product"],
                int(row["Orders"]),
                money(row["Revenue"]),
                money(row["AverageOrderValue"]),
            ]
        )
    product_table = Table(product_rows, colWidths=[1.45 * inch, 0.8 * inch, 1.45 * inch, 1.45 * inch])
    product_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#244B5A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D2D9")),
            ]
        )
    )
    story.extend([product_table, Spacer(1, 0.18 * inch)])

    story.extend(
        [
            Paragraph("Trend Note", heading),
            Paragraph(
                f"The highest revenue month was {audit['highest_revenue_month']} with "
                f"{money(audit['highest_month_revenue'])} revenue. Monthly trends are included "
                "in the workbook and CSV output.",
                body,
            ),
            Spacer(1, 0.12 * inch),
            Paragraph(f"Generated on {audit['generated_at']}", body),
        ]
    )

    doc.build(story)


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(INPUT_CSV)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    numeric_cols = ["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]
    stats = (
        df[numeric_cols]
        .agg(["count", "mean", "median", "min", "max", "std"])
        .T.reset_index()
        .rename(
            columns={
                "index": "Column",
                "count": "Count",
                "mean": "Mean",
                "median": "Median",
                "min": "Min",
                "max": "Max",
                "std": "StdDev",
            }
        )
    )
    stats["Count"] = stats["Count"].astype(int)

    monthly = (
        df.groupby("Month", as_index=False)
        .agg(Orders=("OrderID", "count"), Revenue=("TotalPrice", "sum"), AverageOrderValue=("TotalPrice", "mean"))
        .sort_values("Month")
    )
    monthly["Revenue"] = monthly["Revenue"].round(2)
    monthly["AverageOrderValue"] = monthly["AverageOrderValue"].round(2)

    product = (
        df.groupby("Product", as_index=False)
        .agg(Orders=("OrderID", "count"), QuantitySold=("Quantity", "sum"), Revenue=("TotalPrice", "sum"))
    )
    product["AverageOrderValue"] = (product["Revenue"] / product["Orders"]).round(2)
    product["Revenue"] = product["Revenue"].round(2)
    product = product.sort_values("Revenue", ascending=False)

    status = (
        df.groupby("OrderStatus", as_index=False)
        .agg(Orders=("OrderID", "count"), Revenue=("TotalPrice", "sum"))
        .sort_values("Orders", ascending=False)
    )
    status["Revenue"] = status["Revenue"].round(2)

    payment = (
        df.groupby("PaymentMethod", as_index=False)
        .agg(Orders=("OrderID", "count"), Revenue=("TotalPrice", "sum"), AverageOrderValue=("TotalPrice", "mean"))
        .sort_values("Orders", ascending=False)
    )
    payment["Revenue"] = payment["Revenue"].round(2)
    payment["AverageOrderValue"] = payment["AverageOrderValue"].round(2)

    q1 = df["TotalPrice"].quantile(0.25)
    q3 = df["TotalPrice"].quantile(0.75)
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    lower = max(0, q1 - 1.5 * iqr)
    outliers = df[(df["TotalPrice"] < lower) | (df["TotalPrice"] > upper)].copy()
    outliers["OutlierReason"] = outliers["TotalPrice"].apply(lambda value: "High TotalPrice" if value > upper else "Low TotalPrice")
    outliers = outliers.sort_values("TotalPrice", ascending=False)

    top_product = product.iloc[0]
    highest_month = monthly.sort_values("Revenue", ascending=False).iloc[0]
    highest_status = status.iloc[0]
    top_payment = payment.iloc[0]
    total_revenue = float(df["TotalPrice"].sum())
    total_orders = int(len(df))

    insights = [
        f"Total revenue is {money(total_revenue)} across {total_orders} orders.",
        f"{top_product['Product']} is the top revenue product with {money(float(top_product['Revenue']))} revenue.",
        f"{highest_month['Month']} is the highest revenue month with {money(float(highest_month['Revenue']))} revenue.",
        f"{highest_status['OrderStatus']} is the most common order status with {int(highest_status['Orders'])} orders.",
        f"{top_payment['PaymentMethod']} is the most used payment method with {int(top_payment['Orders'])} orders.",
        f"IQR outlier detection found {len(outliers)} high/low TotalPrice outlier records.",
    ]

    audit = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_file": str(INPUT_CSV),
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "average_order_value": round(float(df["TotalPrice"].mean()), 2),
        "median_order_value": round(float(df["TotalPrice"].median()), 2),
        "date_min": df["Date"].min().strftime("%Y-%m-%d"),
        "date_max": df["Date"].max().strftime("%Y-%m-%d"),
        "top_product_by_revenue": str(top_product["Product"]),
        "highest_revenue_month": str(highest_month["Month"]),
        "highest_month_revenue": round(float(highest_month["Revenue"]), 2),
        "most_common_status": str(highest_status["OrderStatus"]),
        "most_used_payment_method": str(top_payment["PaymentMethod"]),
        "total_price_iqr_lower_bound": round(float(lower), 2),
        "total_price_iqr_upper_bound": round(float(upper), 2),
        "total_price_outlier_count": int(len(outliers)),
        "outlier_rate": pct(len(outliers) / total_orders),
        "insights": insights,
    }

    stats.to_csv(SUMMARY_CSV, index=False)
    monthly.to_csv(MONTHLY_CSV, index=False)
    product.to_csv(PRODUCT_CSV, index=False)
    outliers.to_csv(OUTLIERS_CSV, index=False)
    AUDIT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    build_pdf(audit, stats, monthly, product)

    README_OUT.write_text(
        "\n".join(
            [
                "Project 2: Exploratory Data Analysis (EDA)",
                "DecodeLabs Data Analytics Internship",
                "",
                "Objective",
                "Analyze the cleaned ecommerce orders dataset to understand basic statistics, trends, distributions, and outliers.",
                "",
                "Files",
                "- project2_eda_workbook.xlsx: EDA workbook with summary, trend, product, and outlier sheets.",
                "- project2_eda_report.pdf: EDA report with key findings.",
                "- project2_eda_summary.csv: Descriptive statistics.",
                "- project2_monthly_trends.csv: Month-wise order and revenue trends.",
                "- project2_product_summary.csv: Product-level order and revenue summary.",
                "- project2_outliers.csv: IQR-based TotalPrice outlier records.",
                "",
                "Key Results",
                f"- Total orders: {audit['total_orders']}",
                f"- Total revenue: {money(audit['total_revenue'])}",
                f"- Average order value: {money(audit['average_order_value'])}",
                f"- Top product by revenue: {audit['top_product_by_revenue']}",
                f"- Highest revenue month: {audit['highest_revenue_month']}",
                f"- TotalPrice outliers: {audit['total_price_outlier_count']}",
                "",
                "How to reproduce",
                "1. Keep outputs/project1_cleaned_dataset.csv available.",
                "2. Run: python work/eda_project2.py",
                "3. Run: node work/build_project2_workbook.mjs",
                "4. Run: python work/qa_project2.py",
                "",
            ]
        ),
        encoding="utf-8",
    )

    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
