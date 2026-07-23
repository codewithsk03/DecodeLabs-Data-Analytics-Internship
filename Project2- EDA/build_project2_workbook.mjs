import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = path.resolve(import.meta.dirname, "..");
const outputs = path.join(root, "outputs");
const work = path.join(root, "work");
const xlsxPath = path.join(outputs, "project2_eda_workbook.xlsx");
const previewPath = path.join(work, "project2_workbook_preview.png");
const audit = JSON.parse(await fs.readFile(path.join(work, "project2_eda_audit.json"), "utf8"));

async function readCsvWorkbook(fileName, sheetName) {
  const csvText = await fs.readFile(path.join(outputs, fileName), "utf8");
  return Workbook.fromCSV(csvText, { sheetName });
}

const workbook = Workbook.create();
const dashboard = workbook.worksheets.add("Dashboard");
dashboard.showGridLines = false;

dashboard.getRange("A1:H1").merge();
dashboard.getRange("A1").values = [["Project 2: Exploratory Data Analysis"]];
dashboard.getRange("A1").format = {
  fill: "#244B5A",
  font: { bold: true, color: "#FFFFFF", size: 16 },
};

dashboard.getRange("A3:D10").values = [
  ["Metric", "Value", "Metric", "Value"],
  ["Total Orders", audit.total_orders, "Total Revenue", audit.total_revenue],
  ["Average Order Value", audit.average_order_value, "Median Order Value", audit.median_order_value],
  ["Date Range", `${audit.date_min} to ${audit.date_max}`, "Outliers", audit.total_price_outlier_count],
  ["Top Product", audit.top_product_by_revenue, "Highest Month", audit.highest_revenue_month],
  ["Most Used Payment", audit.most_used_payment_method, "Most Common Status", audit.most_common_status],
  ["IQR Lower Bound", audit.total_price_iqr_lower_bound, "IQR Upper Bound", audit.total_price_iqr_upper_bound],
  ["Outlier Rate", audit.outlier_rate, "Source", "Project 1 cleaned dataset"],
];
dashboard.getRange("A3:D3").format = {
  fill: "#2F6F66",
  font: { bold: true, color: "#FFFFFF" },
};
dashboard.getRange("A3:D10").format.borders = { preset: "all", style: "thin", color: "#C7D2D9" };
dashboard.getRange("B4:B9").setNumberFormat("#,##0.00");
dashboard.getRange("D4:D9").setNumberFormat("#,##0.00");

dashboard.getRange("A12:B18").values = [
  ["Key Observation", "Detail"],
  ...audit.insights.map((insight, index) => [`Insight ${index + 1}`, insight]),
];
dashboard.getRange("A12:B12").format = {
  fill: "#244B5A",
  font: { bold: true, color: "#FFFFFF" },
};
dashboard.getRange("A12:B18").format.borders = { preset: "all", style: "thin", color: "#C7D2D9" };
dashboard.getRange("B13:B18").format = { wrapText: true };
dashboard.getRange("A:D").format.autofitColumns();
dashboard.getRange("A:A").format.columnWidthPx = 180;
dashboard.getRange("B:B").format.columnWidthPx = 280;
dashboard.getRange("C:C").format.columnWidthPx = 170;
dashboard.getRange("D:D").format.columnWidthPx = 190;

const imports = [
  ["project2_eda_summary.csv", "Basic_Stats"],
  ["project2_monthly_trends.csv", "Monthly_Trends"],
  ["project2_product_summary.csv", "Product_Summary"],
  ["project2_outliers.csv", "Outliers"],
];

for (const [fileName, sheetName] of imports) {
  const imported = await readCsvWorkbook(fileName, sheetName);
  const source = imported.worksheets.getItem(sheetName);
  const target = workbook.worksheets.add(sheetName);
  target.showGridLines = false;
  const used = source.getUsedRange(true);
  target.getRangeByIndexes(0, 0, used.rowCount, used.columnCount).values = used.values;
  target.freezePanes.freezeRows(1);
  const lastCol = String.fromCharCode("A".charCodeAt(0) + used.columnCount - 1);
  const rangeAddress = `A1:${lastCol}${used.rowCount}`;
  target.tables.add(rangeAddress, true, `${sheetName.replace(/[^A-Za-z0-9]/g, "")}Table`);
  target.getRange(`A1:${lastCol}1`).format = {
    fill: "#2F6F66",
    font: { bold: true, color: "#FFFFFF" },
  };
  target.getRange(rangeAddress).format.autofitColumns();
}

const monthly = workbook.worksheets.getItem("Monthly_Trends");
const chart = monthly.charts.add("line", monthly.getRange("A1:C37"));
chart.title = "Monthly Orders and Revenue Trend";
chart.hasLegend = true;
chart.xAxis = { axisType: "textAxis", textStyle: { fontSize: 9 } };
chart.yAxis = { numberFormatCode: "#,##0" };
chart.setPosition("E2", "L18");

const product = workbook.worksheets.getItem("Product_Summary");
const productChart = product.charts.add("bar", product.getRange("A1:C9"));
productChart.title = "Revenue by Product";
productChart.hasLegend = true;
productChart.yAxis = { numberFormatCode: "#,##0" };
productChart.setPosition("F2", "M18");

const errors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 100 },
  summary: "Project 2 workbook formula error scan",
});
console.log(errors.ndjson);

const preview = await workbook.render({
  sheetName: "Dashboard",
  autoCrop: "all",
  scale: 1,
  format: "png",
});
await fs.writeFile(previewPath, new Uint8Array(await preview.arrayBuffer()));

const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(xlsxPath);
console.log(`Saved ${xlsxPath}`);
