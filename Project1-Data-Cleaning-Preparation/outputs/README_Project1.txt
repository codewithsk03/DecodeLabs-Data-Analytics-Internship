Project 1: Data Cleaning & Preparation
DecodeLabs Data Analytics Internship

Deliverables
- project1_cleaned_dataset.csv: Cleaned dataset for submission.
- project1_cleaned_dataset.xlsx: Excel-ready cleaned workbook.
- project1_change_log.pdf: Audit summary and change log.
- README_Project1.txt: This guide.

How to reproduce
1. Run: python work/clean_project1.py
2. Run: node work/build_workbook.mjs
3. Run: python work/qa_project1.py

Cleaning decisions
- Date was parsed and saved in ISO yyyy-mm-dd format.
- Quantity, UnitPrice, ItemsInCart, and TotalPrice were converted to numeric values.
- Text fields were trimmed and normalized for spacing.
- Missing CouponCode values were replaced with NO_COUPON.
- TotalPrice was recalculated as Quantity x UnitPrice rounded to 2 decimals.

Final verification
- Final rows: 1200
- Duplicate OrderIDs: 0
- Invalid dates: 0
- Numeric conversion failures: 0
- TotalPrice mismatches: 0

Source
https://docs.google.com/spreadsheets/d/1N4-eLmaH5I2oNfUTh-qppwjMmC0Ktqhh/gviz/tq?tqx=out:csv&gid=727130089
