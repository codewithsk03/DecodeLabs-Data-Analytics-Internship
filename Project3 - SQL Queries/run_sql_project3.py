from __future__ import annotations

import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
WORK = ROOT / "work"
QUERY_RESULTS = OUTPUTS / "project3_query_results"

INPUT_CSV = OUTPUTS / "project1_cleaned_dataset.csv"
SQL_FILE = WORK / "SQL_Queries_Project3.sql"
DB_FILE = WORK / "project3_orders.sqlite"
AUDIT_JSON = WORK / "project3_sql_audit.json"
REPORT_PDF = OUTPUTS / "project3_sql_report.pdf"
README_OUT = OUTPUTS / "README_Project3.txt"


QUERIES = [
    {
        "id": "01_preview_orders",
        "title": "Preview the cleaned orders table",
        "sql": """
            SELECT OrderID, Date, CustomerID, Product, Quantity, UnitPrice,
                   PaymentMethod, OrderStatus, TotalPrice
            FROM orders
            LIMIT 10;
        """,
        "insight": "The orders table loaded successfully and contains clean ecommerce order fields.",
    },
    {
        "id": "02_overall_summary",
        "title": "Overall business summary",
        "sql": """
            SELECT
                COUNT(*) AS TotalOrders,
                ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                ROUND(AVG(TotalPrice), 2) AS AverageOrderValue,
                ROUND(MIN(TotalPrice), 2) AS MinimumOrderValue,
                ROUND(MAX(TotalPrice), 2) AS MaximumOrderValue
            FROM orders;
        """,
        "insight": "This query gives the main business KPIs using COUNT, SUM, AVG, MIN, and MAX.",
    },
    {
        "id": "03_product_revenue",
        "title": "Product-wise revenue and order count",
        "sql": """
            SELECT Product, COUNT(*) AS TotalOrders, SUM(Quantity) AS QuantitySold,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY Product
            ORDER BY TotalRevenue DESC;
        """,
        "insight": "Product grouping identifies which products contribute the highest revenue.",
    },
    {
        "id": "04_monthly_revenue",
        "title": "Monthly revenue trend",
        "sql": """
            SELECT strftime('%Y-%m', Date) AS Month, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY strftime('%Y-%m', Date)
            ORDER BY Month;
        """,
        "insight": "Month-wise grouping shows revenue and order trend over time.",
    },
    {
        "id": "05_order_status_summary",
        "title": "Order status summary",
        "sql": """
            SELECT OrderStatus, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY OrderStatus
            ORDER BY TotalOrders DESC;
        """,
        "insight": "Order status grouping shows how many orders are delivered, shipped, pending, returned, or cancelled.",
    },
    {
        "id": "06_payment_method_summary",
        "title": "Payment method summary",
        "sql": """
            SELECT PaymentMethod, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY PaymentMethod
            ORDER BY TotalOrders DESC;
        """,
        "insight": "Payment method grouping identifies the most frequently used payment channels.",
    },
    {
        "id": "07_high_value_orders",
        "title": "High value orders",
        "sql": """
            SELECT OrderID, Date, CustomerID, Product, Quantity, UnitPrice,
                   PaymentMethod, OrderStatus, TotalPrice
            FROM orders
            WHERE TotalPrice > 3000
            ORDER BY TotalPrice DESC;
        """,
        "insight": "WHERE filters isolate high-value orders above 3000.",
    },
    {
        "id": "08_delivered_orders",
        "title": "Delivered orders only",
        "sql": """
            SELECT OrderID, Date, Product, Quantity, TotalPrice, PaymentMethod
            FROM orders
            WHERE OrderStatus = 'Delivered'
            ORDER BY Date;
        """,
        "insight": "WHERE filters completed delivered orders for focused analysis.",
    },
    {
        "id": "09_referral_source_performance",
        "title": "Referral source performance",
        "sql": """
            SELECT ReferralSource, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY ReferralSource
            ORDER BY TotalRevenue DESC;
        """,
        "insight": "Referral source grouping compares revenue performance across acquisition channels.",
    },
    {
        "id": "10_coupon_usage_analysis",
        "title": "Coupon usage analysis",
        "sql": """
            SELECT
                CASE WHEN CouponCode = 'NO_COUPON' THEN 'No Coupon'
                     ELSE 'Coupon Used'
                END AS CouponUsage,
                COUNT(*) AS TotalOrders,
                ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY CASE WHEN CouponCode = 'NO_COUPON' THEN 'No Coupon'
                          ELSE 'Coupon Used'
                     END
            ORDER BY TotalOrders DESC;
        """,
        "insight": "CASE groups coupon and non-coupon orders to compare order volume and revenue.",
    },
    {
        "id": "11_high_revenue_products",
        "title": "Products with revenue above 180000",
        "sql": """
            SELECT Product, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue
            FROM orders
            GROUP BY Product
            HAVING SUM(TotalPrice) > 180000
            ORDER BY TotalRevenue DESC;
        """,
        "insight": "HAVING filters grouped products whose revenue crosses 180000.",
    },
]


def clean_sql(sql: str) -> str:
    return re.sub(r"\s+", " ", sql.strip())


def money(value: float) -> str:
    return f"{value:,.2f}"


def write_sql_file() -> None:
    header = [
        "-- Project 3: SQL Data Analysis",
        "-- Dataset: Cleaned ecommerce orders from Project 1",
        "-- Table name used in SQLite: orders",
        "",
    ]
    lines = header[:]
    for query in QUERIES:
        lines.append(f"-- {query['id']}: {query['title']}")
        lines.append(query["sql"].strip())
        lines.append("")
    SQL_FILE.write_text("\n".join(lines), encoding="utf-8")


def build_report(audit: dict, results: dict[str, pd.DataFrame]) -> None:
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
        title="Project 3 SQL Data Analysis Report",
    )

    story = [
        Paragraph("Project 3: SQL Data Analysis", title),
        Paragraph("DecodeLabs Data Analytics Internship - Week 3", body),
        Spacer(1, 0.2 * inch),
        Paragraph("Objective", heading),
        Paragraph(
            "Use SQL queries to extract insights from the cleaned ecommerce orders dataset "
            "using SELECT, WHERE, ORDER BY, GROUP BY, COUNT, SUM, and AVG.",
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
        ["Top Product by Revenue", audit["top_product"]],
        ["Highest Revenue Month", audit["highest_month"]],
        ["Most Used Payment Method", audit["top_payment_method"]],
        ["High Value Orders > 3000", audit["high_value_orders"]],
    ]
    table = Table(summary_rows, colWidths=[2.6 * inch, 2.3 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#244B5A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D2D9")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F7F8")]),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.extend([table, Spacer(1, 0.18 * inch)])

    story.append(Paragraph("Key SQL Queries Used", heading))
    concept_labels = {
        "SELECT": "SELECT",
        "WHERE": "WHERE",
        "ORDER BY": "ORDER",
        "GROUP BY": "GROUP",
        "COUNT": "COUNT",
        "SUM": "SUM",
        "AVG": "AVG",
        "HAVING": "HAVING",
    }
    query_rows = [["Query", "SQL Concept", "Rows"]]
    for query in QUERIES:
        concepts = []
        sql = query["sql"].upper()
        for word in ["SELECT", "WHERE", "ORDER BY", "GROUP BY", "COUNT", "SUM", "AVG", "HAVING"]:
            if word in sql:
                concepts.append(concept_labels[word])
        query_rows.append([query["title"], ", ".join(concepts), len(results[query["id"]])])
    query_table = Table(query_rows, colWidths=[2.55 * inch, 2.35 * inch, 0.55 * inch])
    query_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2F6F66")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D2D9")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.extend([query_table, Spacer(1, 0.18 * inch)])

    story.append(Paragraph("Business Observations", heading))
    for insight in audit["insights"]:
        story.append(Paragraph(f"- {insight}", body))

    product = results["03_product_revenue"].head(5)
    story.extend([Spacer(1, 0.18 * inch), Paragraph("Top 5 Products by Revenue", heading)])
    product_rows = [["Product", "Orders", "Quantity", "Revenue"]]
    for _, row in product.iterrows():
        product_rows.append(
            [
                row["Product"],
                int(row["TotalOrders"]),
                int(row["QuantitySold"]),
                money(float(row["TotalRevenue"])),
            ]
        )
    product_table = Table(product_rows, colWidths=[1.4 * inch, 0.9 * inch, 0.9 * inch, 1.4 * inch])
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
    story.extend([product_table, Spacer(1, 0.15 * inch)])
    story.append(Paragraph(f"Generated on {audit['generated_at']}", body))
    doc.build(story)


def write_readme(audit: dict) -> None:
    README_OUT.write_text(
        "\n".join(
            [
                "Project 3: SQL Data Analysis",
                "DecodeLabs Data Analytics Internship",
                "",
                "Objective",
                "Use SQL queries to extract insights from the cleaned ecommerce orders dataset.",
                "",
                "SQL concepts covered",
                "- SELECT",
                "- WHERE",
                "- ORDER BY",
                "- GROUP BY",
                "- COUNT, SUM, AVG",
                "- CASE and HAVING",
                "",
                "Files",
                "- SQL_Queries_Project3.sql: All SQL queries used in the analysis.",
                "- run_sql_project3.py: Loads the cleaned CSV into SQLite and runs the SQL queries.",
                "- project3_query_results/: CSV outputs for each query.",
                "- project3_sql_report.pdf: SQL analysis summary report.",
                "- qa_project3.py: QA script to verify outputs.",
                "",
                "Key results",
                f"- Total orders: {audit['total_orders']}",
                f"- Total revenue: {money(audit['total_revenue'])}",
                f"- Average order value: {money(audit['average_order_value'])}",
                f"- Top product by revenue: {audit['top_product']}",
                f"- Highest revenue month: {audit['highest_month']}",
                f"- Most used payment method: {audit['top_payment_method']}",
                f"- High value orders above 3000: {audit['high_value_orders']}",
                "",
                "How to reproduce",
                "1. Keep outputs/project1_cleaned_dataset.csv available.",
                "2. Run: python work/run_sql_project3.py",
                "3. Run: python work/qa_project3.py",
                "",
            ]
        ),
        encoding="utf-8",
    )


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    QUERY_RESULTS.mkdir(parents=True, exist_ok=True)
    write_sql_file()

    df = pd.read_csv(INPUT_CSV)
    numeric_cols = ["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.strftime("%Y-%m-%d")

    if DB_FILE.exists():
        DB_FILE.unlink()

    with sqlite3.connect(DB_FILE) as conn:
        df.to_sql("orders", conn, index=False, if_exists="replace")
        results: dict[str, pd.DataFrame] = {}
        for query in QUERIES:
            result = pd.read_sql_query(clean_sql(query["sql"]), conn)
            results[query["id"]] = result
            result.to_csv(QUERY_RESULTS / f"{query['id']}.csv", index=False)

    overall = results["02_overall_summary"].iloc[0]
    product_top = results["03_product_revenue"].iloc[0]
    month_top = results["04_monthly_revenue"].sort_values("TotalRevenue", ascending=False).iloc[0]
    payment_top = results["06_payment_method_summary"].iloc[0]
    status_top = results["05_order_status_summary"].iloc[0]

    audit = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_file": str(INPUT_CSV),
        "database_file": str(DB_FILE),
        "query_count": len(QUERIES),
        "total_orders": int(overall["TotalOrders"]),
        "total_revenue": round(float(overall["TotalRevenue"]), 2),
        "average_order_value": round(float(overall["AverageOrderValue"]), 2),
        "max_order_value": round(float(overall["MaximumOrderValue"]), 2),
        "top_product": str(product_top["Product"]),
        "top_product_revenue": round(float(product_top["TotalRevenue"]), 2),
        "highest_month": str(month_top["Month"]),
        "highest_month_revenue": round(float(month_top["TotalRevenue"]), 2),
        "top_payment_method": str(payment_top["PaymentMethod"]),
        "top_payment_orders": int(payment_top["TotalOrders"]),
        "most_common_status": str(status_top["OrderStatus"]),
        "most_common_status_orders": int(status_top["TotalOrders"]),
        "high_value_orders": int(len(results["07_high_value_orders"])),
        "delivered_orders": int(len(results["08_delivered_orders"])),
        "insights": [
            f"Total revenue is {money(float(overall['TotalRevenue']))} across {int(overall['TotalOrders'])} orders.",
            f"{product_top['Product']} is the top product by revenue with {money(float(product_top['TotalRevenue']))}.",
            f"{month_top['Month']} is the highest revenue month with {money(float(month_top['TotalRevenue']))}.",
            f"{payment_top['PaymentMethod']} is the most used payment method with {int(payment_top['TotalOrders'])} orders.",
            f"{status_top['OrderStatus']} is the most common order status with {int(status_top['TotalOrders'])} orders.",
            f"{len(results['07_high_value_orders'])} high-value orders have TotalPrice above 3000.",
        ],
        "result_files": [f"{query['id']}.csv" for query in QUERIES],
    }

    AUDIT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    build_report(audit, results)
    write_readme(audit)
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
