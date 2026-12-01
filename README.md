# Amazon E-Commerce Sales Analytics

A reproducible **synthetic retail portfolio project**, inspired by marketplace operations. It is not Amazon data and is not affiliated with Amazon. Run it locally to generate a nine-table relational dataset, answer 12 business questions, export a Power BI star schema, and produce a revenue chart.

## Run

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e '.[dev]'
sales-analytics --output outputs
pytest -q
```

Run commands from this repository root. Python 3.10+ is required. Default seed 42 creates **31,000 orders, 750 customers, and 12 states**; use `--orders 1000` for a quick run. No credentials or external services are required. Existing `sales.sqlite` in the selected output folder is replaced. Output folder contains a SQLite database, all nine source-table CSVs, `fact_sales.csv`, dimension CSVs, `metrics.json`, 12 query CSVs and a revenue PNG. See `outputs/demo/metrics.json` for the committed small review artifact from the full default dataset. Full source tables are generated on demand.

## What this implements

- Relational constraints, order-line financial calculations, order-level operational metrics, inventory exceptions, and customer/state segmentation.
- SQL CTEs, `RANK`, `LAG`, and window functions in `sql/business_questions.sql`; every query runs on the generated database.
- Power BI import instructions, DAX, a five-page dashboard specification, KPI definitions and reconciliation checks in `powerbi/`.
- Tests for referential integrity, aggregate reconciliation, deterministic generation, delivery rules and denominator correctness.

**Power BI Desktop is required to assemble and validate the interactive report. No `.pbix` report is included or claimed as built.** Python PNGs are previews only. The five-page layout and measures are implementation assets.

## Metric contract

All amounts are INR and exclude tax and shipping fees. Gross sales = quantity × sale-time unit price over all lines, before discounts, including undelivered orders. Delivered net revenue = gross minus line discounts for Delivered orders only. Delivered profit = delivered net revenue minus sale-time line costs; margin = profit / delivered net revenue. Returns/cancellations use distinct orders / all orders. Late dispatch is dispatch more than two calendar days after order, divided by dispatched orders; pending and cancelled orders without a shipment are excluded. Inventory exceptions count product–warehouse rows with stock below reorder point, not unique products. Inventory is a single snapshot and is not reconstructed from order history.

## Evidence and provenance

The resume brief cites INR 25.69 crore gross sales, INR 21.9 crore delivered revenue, 35.3% margin, 14.6% returns/cancellations, 31.5% late dispatch and 46 inventory exceptions. Those are **unverified reference claims**: the original nine tables were not supplied. This project does not tune generated data to reproduce them. Actual calculated demo metrics are written by the pipeline; replace the synthetic dataset and rerun before presenting results as business evidence. Synthetic names are generic IDs and no personal information is included.

## Repository map

`src/sales_analytics/` generation and analysis; `sql/` schema and questions; `powerbi/` report build kit; `tests/` data and financial checks; `.github/workflows/ci.yml` automated validation. SQLite makes the SQL runnable without infrastructure; SQL dialect is documented as SQLite, not PostgreSQL. This project uses deterministic rules and pseudorandom transactions, not a claim about real customer behavior.
