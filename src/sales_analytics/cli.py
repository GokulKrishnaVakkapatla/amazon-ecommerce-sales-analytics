"""Generate synthetic normalized retail data and reproducible analytical exports."""
import argparse
from datetime import date, timedelta
import json
from pathlib import Path
import random
import sqlite3
import pandas as pd

SQL_DIR = Path(__file__).resolve().parent / 'sql'
TABLES = ('states', 'customers', 'categories', 'products', 'warehouses', 'inventory', 'orders', 'order_items', 'shipments')


def generate(db: Path, orders: int = 31000, seed: int = 42):
    if orders < 1:
        raise ValueError('orders must be positive')
    db.parent.mkdir(parents=True, exist_ok=True)
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.executescript((SQL_DIR / 'schema.sql').read_text())
    rng = random.Random(seed)
    states = ['Maharashtra', 'Karnataka', 'Telangana', 'Tamil Nadu', 'Delhi', 'Gujarat', 'Rajasthan', 'Uttar Pradesh', 'West Bengal', 'Kerala', 'Punjab', 'Madhya Pradesh']
    con.executemany('INSERT INTO states VALUES (?,?)', enumerate(states, 1))
    con.executemany('INSERT INTO customers VALUES (?,?,?)', [(i, rng.randint(1,12), rng.choice(['New','Returning','Premium'])) for i in range(1,751)])
    con.executemany('INSERT INTO categories VALUES (?,?)', enumerate(['Electronics','Home','Fashion','Books','Beauty','Sports'], 1))
    products = [(i, (i-1)%6+1, f'Product {i:03}', rng.randint(200,20000), 0) for i in range(1,121)]
    products = [(*p[:4], round(p[3]*rng.uniform(.4,.8),2)) for p in products]
    con.executemany('INSERT INTO products VALUES (?,?,?,?,?)', products)
    con.executemany('INSERT INTO warehouses VALUES (?,?)', [(i, f'Warehouse {i}') for i in range(1,5)])
    con.executemany('INSERT INTO inventory VALUES (?,?,?,?)', [(p[0], w, rng.randint(0,180), 20) for p in products for w in range(1,5)])
    item_id = 0
    for i in range(1,orders+1):
        day = date(2026,1,1) + timedelta(days=rng.randrange(273))
        status = rng.choices(['Delivered','Returned','Cancelled','Processing'], [80,8,7,5])[0]
        con.execute('INSERT INTO orders VALUES (?,?,?,?)', (i,rng.randint(1,750), day.isoformat(), status))
        for _ in range(rng.randint(1,3)):
            p = rng.choice(products)
            quantity = rng.randint(1,3)
            item_id += 1
            con.execute('INSERT INTO order_items VALUES (?,?,?,?,?,?,?)', (item_id, i,p[0],quantity,p[3],round(quantity*p[3]*rng.choice([0,.05,.1,.15]),2),p[4]))
        if status in ('Delivered','Returned'):
            dispatch = day + timedelta(days=rng.choices([0,1,2,3,4,5],[5,30,35,15,10,5])[0])
            con.execute('INSERT INTO shipments VALUES (?,?,?,?,?)', (i,i,rng.randint(1,4),dispatch.isoformat(),(dispatch+timedelta(days=rng.randint(1,7))).isoformat()))
    con.commit()
    return con


def metrics(con):
    rows = pd.read_sql_query('''SELECT o.order_id,o.status,o.order_date,c.state_id,i.*,i.quantity*i.unit_price AS gross_sales,i.quantity*i.unit_price-i.discount_amount AS net_sales,i.quantity*i.unit_cost AS cost FROM orders o JOIN customers c USING(customer_id) JOIN order_items i USING(order_id)''',con)
    delivered = rows[rows.status.eq('Delivered')]
    revenue = float(delivered.net_sales.sum())
    order_metrics = con.execute("SELECT COUNT(*),SUM(status IN ('Returned','Cancelled')) FROM orders").fetchone()
    dispatch = con.execute("SELECT COUNT(*),SUM(julianday(dispatch_date)-julianday(order_date)>2) FROM shipments JOIN orders USING(order_id) WHERE dispatch_date IS NOT NULL").fetchone()
    profit = float((delivered.net_sales-delivered.cost).sum())
    return {'provenance':'synthetic seed-generated demonstration; not actual Amazon data','orders':order_metrics[0], 'customers':con.execute('SELECT COUNT(*) FROM customers').fetchone()[0], 'states':12, 'gross_sales_inr':round(float(rows.gross_sales.sum()),2), 'delivered_net_revenue_inr':round(revenue,2), 'delivered_profit_inr':round(profit,2), 'delivered_profit_margin':profit/revenue if revenue else None, 'return_cancellation_rate':order_metrics[1]/order_metrics[0], 'late_dispatch_rate':dispatch[1]/dispatch[0] if dispatch[0] else None, 'dispatched_orders':dispatch[0], 'low_stock_product_warehouse_rows':con.execute('SELECT COUNT(*) FROM inventory WHERE stock_qty<reorder_point').fetchone()[0]}


def export(con, output):
    output.mkdir(parents=True,exist_ok=True)
    for table in TABLES:
        pd.read_sql_query(f'SELECT * FROM {table}',con).to_csv(output/f'{table}.csv',index=False)
    fact = pd.read_sql_query('''SELECT i.*,o.customer_id,c.state_id,p.category_id,o.order_date,o.status,i.quantity*i.unit_price AS gross_sales,i.quantity*i.unit_price-i.discount_amount AS net_sales,i.quantity*i.unit_cost AS cost,s.warehouse_id,s.dispatch_date,s.delivery_date FROM order_items i JOIN orders o USING(order_id) JOIN customers c USING(customer_id) JOIN products p USING(product_id) LEFT JOIN shipments s USING(order_id)''',con)
    fact.to_csv(output/'fact_sales.csv',index=False)
    dates=pd.DataFrame({'date':pd.date_range(fact.order_date.min(),fact.order_date.max())})
    dates['year']=dates.date.dt.year; dates['month']=dates.date.dt.month; dates['year_month']=dates.date.dt.strftime('%Y-%m')
    dates.to_csv(output/'dim_date.csv',index=False)
    (output/'metrics.json').write_text(json.dumps(metrics(con),indent=2)+'\n')
    for block in (SQL_DIR/'business_questions.sql').read_text().split('-- QUESTION '):
        if not block.strip(): continue
        heading,sql=block.split('\n',1)
        pd.read_sql_query(sql,con).to_csv(output/f'query_{heading.split(":")[0]}.csv',index=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    monthly=fact[fact.status.eq('Delivered')].groupby(fact.order_date.str[:7]).net_sales.sum()/1e7
    ax=monthly.plot.bar(color='#2563eb',figsize=(10,5),title='Synthetic demo — delivered net revenue')
    ax.set_ylabel('INR crore'); ax.set_xlabel('Order month'); plt.tight_layout(); plt.savefig(output/'revenue.png',dpi=160); plt.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--orders',type=int,default=31000)
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--output',type=Path,default=Path('outputs'))
    args=parser.parse_args()
    con=generate(args.output/'sales.sqlite',args.orders,args.seed)
    try:
        export(con,args.output)
        print(json.dumps(metrics(con),indent=2))
    finally:
        con.close()

if __name__=='__main__': main()
