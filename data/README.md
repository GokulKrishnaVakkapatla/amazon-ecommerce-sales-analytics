# Synthetic source data

Run `sales-analytics --output outputs` to generate nine normalized source CSVs and a SQLite database. No source business dataset was provided. Seed 42 is used for the committed demo summaries; all inputs can be regenerated offline.

| Table | Grain and primary key | Relationships |
|---|---|---|
| states | One state, state_id | Customers reference state |
| customers | One synthetic customer, customer_id | Orders reference customer |
| categories | One category, category_id | Products reference category |
| products | One product, product_id | Order lines and inventory reference product |
| warehouses | One warehouse, warehouse_id | Shipments and inventory reference warehouse |
| inventory | One product/warehouse snapshot, composite key | No historical stock movement claim |
| orders | One order, order_id | One customer; many lines; zero or one shipment |
| order_items | One line, order_item_id | Sale-time price/cost retained independently of catalog |
| shipments | One dispatched order, shipment_id | Unique order_id; one warehouse |

Orders run January–September 2026. Each order has one to three lines, and each line has one to three units. A product may appear more than once in an order, representing separate order lines. Delivered and Returned orders have dispatch and delivery dates; Cancelled and Processing orders have no shipment in this synthetic model. Returns do not contribute to recognized delivered revenue or profit. No return/refund ledger, taxes, shipping charges, or partial shipments are modeled.

For real-data use, load validated data conforming to the nine-table schema into a SQLite database, call `export(connection, output_path)` from Python, and independently validate business definitions before interpreting recommendations. Do not directly substitute CSVs without loading constraints and checking financial semantics.
