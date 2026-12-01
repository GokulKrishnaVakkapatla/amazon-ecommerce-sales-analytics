-- QUESTION 01: gross and delivered net revenue
SELECT SUM(quantity*unit_price) gross_sales, SUM(CASE WHEN status='Delivered' THEN quantity*unit_price-discount_amount ELSE 0 END) delivered_net_revenue FROM order_items JOIN orders USING(order_id);
-- QUESTION 02: delivered profit and margin by category
SELECT category_name,SUM(quantity*i.unit_price-discount_amount) net_revenue,SUM(quantity*(i.unit_price-i.unit_cost)-discount_amount) profit,1.0*SUM(quantity*(i.unit_price-i.unit_cost)-discount_amount)/NULLIF(SUM(quantity*i.unit_price-discount_amount),0) margin FROM order_items i JOIN orders USING(order_id) JOIN products USING(product_id) JOIN categories USING(category_id) WHERE status='Delivered' GROUP BY category_name ORDER BY profit DESC;
-- QUESTION 03: monthly growth with LAG
WITH monthly AS (SELECT SUBSTR(order_date,1,7) month,SUM(quantity*unit_price-discount_amount) revenue FROM orders JOIN order_items USING(order_id) WHERE status='Delivered' GROUP BY 1), prior AS (SELECT *,LAG(revenue) OVER(ORDER BY month) prior_revenue FROM monthly) SELECT *,1.0*(revenue-prior_revenue)/NULLIF(prior_revenue,0) growth_rate FROM prior;
-- QUESTION 04: states ranked by delivered revenue
WITH revenue AS (SELECT state_name,SUM(quantity*unit_price-discount_amount) revenue FROM states JOIN customers USING(state_id) JOIN orders USING(customer_id) JOIN order_items USING(order_id) WHERE status='Delivered' GROUP BY state_name) SELECT *,RANK() OVER(ORDER BY revenue DESC) revenue_rank FROM revenue;
-- QUESTION 05: return and cancellation rate at order grain
SELECT COUNT(*) total_orders,SUM(status IN ('Returned','Cancelled')) affected_orders,1.0*SUM(status IN ('Returned','Cancelled'))/COUNT(*) affected_rate FROM orders;
-- QUESTION 06: dispatch performance by warehouse
SELECT warehouse_name,COUNT(*) dispatched_orders,SUM(julianday(dispatch_date)-julianday(order_date)>2) late_orders,AVG(julianday(dispatch_date)-julianday(order_date)>2) late_rate FROM shipments JOIN orders USING(order_id) JOIN warehouses USING(warehouse_id) WHERE dispatch_date IS NOT NULL GROUP BY warehouse_name;
-- QUESTION 07: inventory replenishment exceptions
SELECT product_id,product_name,warehouse_name,stock_qty,reorder_point,reorder_point-stock_qty suggested_minimum_topup FROM inventory JOIN products USING(product_id) JOIN warehouses USING(warehouse_id) WHERE stock_qty<reorder_point ORDER BY stock_qty,product_id;
-- QUESTION 08: delivered average order value by segment
WITH per_order AS (SELECT order_id,segment,SUM(quantity*unit_price-discount_amount) revenue FROM customers JOIN orders USING(customer_id) JOIN order_items USING(order_id) WHERE status='Delivered' GROUP BY order_id,segment) SELECT segment,COUNT(*) orders,AVG(revenue) average_order_value FROM per_order GROUP BY segment;
-- QUESTION 09: top products in each category
WITH revenue AS (SELECT category_name,product_name,SUM(quantity*i.unit_price-discount_amount) revenue FROM order_items i JOIN orders USING(order_id) JOIN products USING(product_id) JOIN categories USING(category_id) WHERE status='Delivered' GROUP BY category_name,product_name), ranked AS (SELECT *,RANK() OVER(PARTITION BY category_name ORDER BY revenue DESC) category_rank FROM revenue) SELECT * FROM ranked WHERE category_rank<=3;
-- QUESTION 10: discount intensity by category
SELECT category_name,SUM(discount_amount) discounts,SUM(quantity*i.unit_price) gross_sales,1.0*SUM(discount_amount)/NULLIF(SUM(quantity*i.unit_price),0) discount_rate FROM order_items i JOIN products USING(product_id) JOIN categories USING(category_id) GROUP BY category_name;
-- QUESTION 11: customers with repeat delivered orders
WITH counts AS (SELECT customer_id,COUNT(*) delivered_orders FROM orders WHERE status='Delivered' GROUP BY customer_id) SELECT COUNT(*) purchasing_customers,SUM(delivered_orders>1) repeat_customers,AVG(delivered_orders>1) repeat_rate FROM counts;
-- QUESTION 12: fulfillment lead time
SELECT warehouse_name,COUNT(*) delivered_shipments,AVG(julianday(delivery_date)-julianday(dispatch_date)) mean_transit_days,AVG(julianday(delivery_date)-julianday(order_date)) mean_order_to_delivery_days FROM shipments JOIN orders USING(order_id) JOIN warehouses USING(warehouse_id) WHERE status='Delivered' AND delivery_date IS NOT NULL GROUP BY warehouse_name;
