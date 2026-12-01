// Create a text parameter OutputFolder, e.g. C:\projects\sales\outputs\
// Paste this function in a blank query named LoadCsv.
(fileName as text) as table =>
let
    Source = Csv.Document(File.Contents(OutputFolder & fileName), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    Headers
// Example separate FactSales query (after creating function):
// let
//     Source = LoadCsv("fact_sales.csv"),
//     Typed = Table.TransformColumnTypes(Source, {
//       {"order_item_id", Int64.Type}, {"order_id", Int64.Type},
//       {"customer_id", Int64.Type}, {"state_id", Int64.Type},
//       {"product_id", Int64.Type}, {"category_id", Int64.Type},
//       {"warehouse_id", Int64.Type}, {"quantity", Int64.Type},
//       {"order_date", type date}, {"dispatch_date", type date},
//       {"delivery_date", type date}, {"gross_sales", Currency.Type},
//       {"net_sales", Currency.Type}, {"cost", Currency.Type},
//       {"discount_amount", Currency.Type}, {"unit_price", Currency.Type},
//       {"unit_cost", Currency.Type}}, "en-US")
// in Typed
