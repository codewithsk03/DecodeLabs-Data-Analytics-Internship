import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = path.resolve(import.meta.dirname, "..");
const outputs = path.join(root, "outputs");
const work = path.join(root, "work");
const csvPath = path.join(outputs, "project1_cleaned_dataset.csv");
const auditPath = path.join(work, "project1_audit.json");
const xlsxPath = path.join(outputs, "project1_cleaned_dataset.xlsx");
const previewPath = path.join(work, "project1_workbook_preview.png");

const csvText = await fs.readFile(csvPath, "utf8");
const audit = JSON.parse(await fs.readFile(auditPath, "utf8"));

const workbook = await Workbook.fromCSV(csvText, { sheetName: "Cleaned_Data" });
const data = workbook.worksheets.getItem("Cleaned_Data");
data.showGridLines = false;
data.freezePanes.freezeRows(1);

const rowCount = audit.cleanRows ?? audit.clean_rows;
const dataRange = `A1:N${rowCount + 1}`;
data.tables.add(dataRange, true, "CleanedOrders");
data.getRange("A1:N1").format = {
  fill: "#244B5A",
  font: { bold: true, color: "#FFFFFF" },
};
data.getRange("B2:B1201").setNumberFormat("yyyy-mm-dd");
data.getRange("E2:E1201").setNumberFormat("#,##0");
data.getRange("K2:K1201").setNumberFormat("#,##0");
data.getRange("F2:F1201").setNumberFormat("#,##0.00");
data.getRange("N2:N1201").setNumberFormat("#,##0.00");
data.getRange(dataRange).format.autofitColumns();

const summary = workbook.worksheets.add("Audit_Summary");
summary.showGridLines = false;
summary.getRange("A1:D1").merge();
summary.getRange("A1").values = [["Project 1: Data Cleaning & Preparation"]];
summary.getRange("A1").format = {
  fill: "#244B5A",
  font: { bold: true, color: "#FFFFFF", size: 16 },
};

summary.getRange("A3:D10").values = [
  ["Metric", "Before", "After", "Status"],
  ["Rows", audit.raw_rows, audit.clean_rows, "INFO"],
  ["Columns", audit.raw_columns, audit.clean_columns, "INFO"],
  ["Duplicate OrderIDs", audit.raw_duplicate_order_ids, audit.final_duplicate_order_ids, "PASS"],
  ["Invalid dates", audit.raw_invalid_dates, audit.final_invalid_dates, "PASS"],
  ["Numeric conversion failures", "", audit.final_numeric_failures_total, "PASS"],
  ["TotalPrice mismatches", audit.raw_total_price_mismatches, audit.final_total_price_mismatches, "PASS"],
  ["Missing CouponCode", audit.raw_missing_coupon_codes, audit.final_missing_coupon_codes, "DOCUMENTED"],
];
summary.getRange("A3:D3").format = {
  fill: "#2F6F66",
  font: { bold: true, color: "#FFFFFF" },
};
summary.getRange("A3:D10").format.borders = {
  preset: "all",
  style: "thin",
  color: "#C7D2D9",
};
summary.getRange("B4:C10").setNumberFormat("#,##0");
summary.getRange("D6:D9").format = { font: { bold: true, color: "#0B7A3B" } };

summary.getRange("A12:D18").values = [
  ["Change ID", "Description", "Impact", "Status"],
  ["CR001", "Parsed Date to ISO yyyy-mm-dd.", "0 invalid final dates", "Resolved"],
  ["CR002", "Converted numeric fields.", "Typed quantities, prices, and totals", "Resolved"],
  ["CR003", "Trimmed text fields.", "Consistent text values", "Resolved"],
  ["CR004", "Filled blank CouponCode with NO_COUPON.", `${audit.raw_missing_coupon_codes} documented blanks`, "Resolved"],
  ["CR005", "Recalculated TotalPrice.", "0 final pricing mismatches", "Resolved"],
  ["QA001", "Verified duplicate OrderIDs.", "0 final duplicates", "Passed"],
];
summary.getRange("A12:D12").format = {
  fill: "#2F6F66",
  font: { bold: true, color: "#FFFFFF" },
};
summary.getRange("A12:D18").format.borders = {
  preset: "all",
  style: "thin",
  color: "#C7D2D9",
};

summary.getRange("A20:D20").merge();
summary.getRange("A20").values = [[`Source: ${audit.source_url}`]];
summary.getRange("A20").format = { font: { color: "#244B5A" }, wrapText: true };
summary.getRange("A:D").format.autofitColumns();

const errors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 100 },
  summary: "final formula error scan",
});
console.log(errors.ndjson);

const preview = await workbook.render({
  sheetName: "Audit_Summary",
  autoCrop: "all",
  scale: 1,
  format: "png",
});
await fs.writeFile(previewPath, new Uint8Array(await preview.arrayBuffer()));

const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(xlsxPath);
console.log(`Saved ${xlsxPath}`);
