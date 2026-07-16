# Project 1: Data Cleaning & Preparation

## Data Analytics Internship – DecodeLabs Technologies

**Batch:** 2026

## Project Objective

This project focuses on transforming a raw ecommerce orders dataset into a clean, consistent, and analysis-ready dataset by applying data quality checks, validation rules, and preprocessing techniques. The objective is to improve data integrity, remove inconsistencies, handle missing values, standardize formats, and ensure reliable reporting and analysis.

## Dataset Overview

The dataset contains ecommerce order records with the following fields:

- OrderID
- Date
- CustomerID
- Product
- Quantity
- UnitPrice
- ShippingAddress
- PaymentMethod
- OrderStatus
- TrackingNumber
- ItemsInCart
- CouponCode
- ReferralSource
- TotalPrice

### Dataset Size

- Records: 1,200
- Columns: 14

## Tools & Technologies

- Python
- Pandas
- Excel
- ReportLab
- PyPDF2

## Data Cleaning Process

1. Imported the raw ecommerce dataset.
2. Identified and handled missing values.
3. Removed duplicate OrderIDs.
4. Standardized Date format to `YYYY-MM-DD`.
5. Converted numeric columns to appropriate data types.
6. Cleaned and standardized text fields.
7. Replaced missing CouponCode values with `NO_COUPON`.
8. Recalculated and verified TotalPrice values.
9. Generated audit logs and QA verification reports.
10. Exported the cleaned dataset to CSV and Excel formats.

## Quality Assurance Results

| Check | Result | Status |
| ------ | ------------- |
| Total Rows | 1200 | ✅ |
| Total Columns | 14 | ✅ |
| Duplicate OrderIDs | 0 | ✅ |
| Invalid Dates | 0 | ✅ |
| Numeric Conversion Errors | 0 | ✅ |
| Missing Values After Cleaning | 0 | ✅ |
| TotalPrice Mismatches | 0 | ✅ |

## Repository Structure

```text
Project1-Data-Cleaning-Preparation/
├── outputs/
│   ├── project1_cleaned_dataset.csv
│   ├── project1_cleaned_dataset.xlsx
│   ├── project1_change_log.pdf
│   └── README_Project1.txt
│
├── Source Code/
│   ├── clean_project1.py
│   ├── qa_project1.py
│   └── build_workbook.mjs
│
├── work/
│   ├── project1_audit.json
│   └── project1_qa_results.json
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Files Included

| File | Description |
| ------ | ------------- |
| project1_cleaned_dataset.csv | Cleaned dataset in CSV format |
| project1_cleaned_dataset.xlsx | Cleaned dataset in Excel format |
| project1_change_log.pdf | Audit report and change log |
| clean_project1.py | Main data cleaning script |
| qa_project1.py | Quality assurance verification script |
| build_workbook.mjs | Script used to generate the Excel workbook |
| project1_audit.json | Audit summary generated during cleaning |
| project1_qa_results.json | QA verification results |

## How to Run

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Data Cleaning

```bash
python "Source Code/clean_project1.py"
```

### Run Quality Assurance Validation

```bash
python "Source Code/qa_project1.py"
```

## Key Skills Demonstrated

- Data Cleaning
- Data Validation
- Data Quality Assessment
- Missing Value Handling
- Duplicate Detection & Removal
- Data Type Standardization
- Pandas Data Manipulation
- Excel Workbook Generation
- Audit Reporting
- Quality Assurance Verification

## Project Deliverables

- Cleaned CSV Dataset
- Cleaned Excel Dataset
- Audit & Change Log PDF
- Automated Data Cleaning Script
- QA Verification Script
- Validation Reports

## Conclusion

The raw ecommerce dataset was successfully cleaned, validated, and transformed into an analysis-ready format. All quality assurance checks passed successfully, ensuring data consistency, accuracy, and reliability. The final dataset is suitable for reporting, visualization, dashboard development, and further business analytics applications.

## Author

**Shubham**  
Data Analytics Intern – DecodeLabs Technologies (2026)

GitHub: [https://github.com/codewithsk03](https://github.com/codewithsk03)
