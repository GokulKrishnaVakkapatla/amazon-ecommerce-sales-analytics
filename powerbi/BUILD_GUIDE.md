# Five-page Power BI report build kit

This is a build specification, not an exported Power BI report. Assemble with Power BI Desktop; validate DAX there. Committed preview `outputs/demo/revenue.png` comes from Python and shows synthetic data.

1. Run the CLI. In Desktop create parameter `OutputFolder` pointing to the output folder, including the trailing separator. Create `LoadCsv` from `import.pq`. Import FactSales plus Customers, Products, Categories, States, Warehouses, Inventory and DimDate CSVs. Rename queries to those capitalizations.
2. Apply the FactSales typing example. Set dimension identifiers and inventory quantities to Whole Number. Set all financial columns to Fixed Decimal, dates to Date. Replace empty dispatch/delivery dates with null if needed. Mark DimDate as date table using its unique `date` field.
3. Model each dimension as the unique side of a **single-direction** one-to-many relationship: Customers.customer_id → FactSales.customer_id; Products.product_id → FactSales.product_id; Categories.category_id → FactSales.category_id; States.state_id → FactSales.state_id; Warehouses.warehouse_id → FactSales.warehouse_id; DimDate.date → FactSales.order_date. Add Products → Inventory and Warehouses → Inventory using matching IDs. Do not also relate Customers to States or Products to Categories; those redundant paths cause ambiguous filtering. Do not import source OrderItems and join it back to FactSales.
4. Create DAX measures one at a time from `measures.dax`. Format INR as currency and ratios as percentages. Labels must say "Synthetic demo" on every page. Inventory is a snapshot and intentionally unaffected by date/customer filters.

## Layout

Use 16:9 canvas, white background, navy titles, blue revenue, teal profit and orange exceptions. Place six KPI cards in a top row; date, state and category slicers in a left rail; two charts in the middle and detailed table along the bottom. Add a page navigator, reset button/bookmark and definitions tooltip. All six KPIs per page are listed below; use real measures, never manually typed numbers.

| Page | Six KPI cards | Charts and table | Slicers |
|---|---|---|---|
| 1 Executive overview | Gross Sales, Delivered Net Revenue, Delivered Profit, Profit Margin, Orders, Return Cancel Rate | Revenue by month; category revenue and profit; state performance matrix | Date, state, category |
| 2 Sales and profitability | Delivered Net Revenue, Delivered Profit, Profit Margin, Delivered AOV, Units, Discount Rate | Monthly revenue trend; category margin heatmap; top product revenue table | Date, category, product |
| 3 Customer and geography | Purchasing Customers, Orders, Delivered Orders, Delivered AOV, Delivered Net Revenue, Return Cancel Rate | State bar chart; customer segment revenue; customer order table | Date, state, segment |
| 4 Fulfillment and exceptions | Orders, Dispatched Orders, Late Dispatch Orders, Late Dispatch Rate, Return Cancel Orders, Return Cancel Rate | Warehouse delay rate; status distribution; late order detail table | Date, warehouse, status |
| 5 Inventory and actions | Low Stock Rows, Replenishment Units, Gross Sales, Delivered Net Revenue, Delivered Profit, Profit Margin | Product × warehouse stock heatmap; stock vs reorder point; replenishment exceptions table | Product, warehouse, category (sales only) |

For Page 5, omit date slicers and add label: "Inventory is a current synthetic snapshot; sales cards cover all generated dates. Category filters affect sales cards, not inventory." Product and warehouse filters affect both where a matching shipment exists; cancelled/pending sales have no warehouse and are excluded by warehouse selection. Do not silently treat missing warehouse keys as dispatched shipments. For a category-filterable inventory visual, merge category labels into Inventory in Power Query and create a dedicated category dimension; validate filter paths before changing this design.

## Validation before sharing

- Clear all filters. Compare nine card values with `metrics.json`. All money should reconcile within INR 0.01 before display rounding.
- Orders must equal 31,000 at default; line count exceeds order count. Use distinct counts for every order KPI.
- Late rate denominator must equal dispatched_orders; exclude blank dispatch dates.
- Independently reproduce figures with `query_01`, `query_02`, `query_05`, `query_06`, and `query_07` exports. Weighted margin must use total profit / total revenue, never the mean of category percentages.
- Click a state and confirm distinct customers and orders filter without financial duplication. Compare filtered table exports against SQL.
- Set date range to a period with no Delivered orders: AOV and margin should be blank, not infinite. Check the original synthetic label remains visible.

## Recommendations supported by this demo

Use query_06 to prioritize warehouses with high dispatch delays, query_07 for minimum replenishment to reorder point, query_02 for category margin reviews, and query_10 to investigate discount intensity. Proposed actions are hypotheses; this synthetic dataset cannot establish causal improvement or real Amazon operations. Targets and SLA impact require actual operations data and follow-up measurements.
