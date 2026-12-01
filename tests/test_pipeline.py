from pathlib import Path
import json
import sqlite3
import pandas as pd
import pytest
from sales_analytics.cli import generate, export, metrics

@pytest.fixture
def con(tmp_path):
    c=generate(tmp_path/'test.sqlite',1000,42)
    yield c
    c.close()

def test_constraints_and_cardinality(con):
    assert con.execute('PRAGMA foreign_key_check').fetchall()==[]
    assert con.execute('SELECT COUNT(*) FROM customers').fetchone()[0]==750
    assert con.execute('SELECT COUNT(*) FROM states').fetchone()[0]==12
    assert con.execute('SELECT COUNT(*) FROM orders').fetchone()[0]==1000
    assert con.execute('SELECT COUNT(*) FROM order_items').fetchone()[0]>1000
    assert con.execute('SELECT COUNT(DISTINCT order_id) FROM order_items').fetchone()[0]==1000
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO orders VALUES (99999,99999,'2026-01-01','Delivered')")

def test_money_reconciles_and_order_denominators(con):
    result=metrics(con)
    independently=con.execute("SELECT SUM(quantity*unit_price-discount_amount), SUM(quantity*(unit_price-unit_cost)-discount_amount) FROM order_items JOIN orders USING(order_id) WHERE status='Delivered'").fetchone()
    assert result['delivered_net_revenue_inr']==pytest.approx(independently[0],abs=.01)
    assert result['delivered_profit_inr']==pytest.approx(independently[1],abs=.01)
    affected=con.execute("SELECT COUNT(*) FROM orders WHERE status IN ('Returned','Cancelled')").fetchone()[0]
    assert result['return_cancellation_rate']==affected/1000
    assert con.execute("SELECT COUNT(*) FROM shipments JOIN orders USING(order_id) WHERE dispatch_date<order_date OR delivery_date<dispatch_date OR status IN ('Cancelled','Processing')").fetchone()[0]==0

def test_export_sql_and_star_schema(con,tmp_path):
    export(con,tmp_path)
    assert len(list(tmp_path.glob('query_*.csv')))==12
    fact=pd.read_csv(tmp_path/'fact_sales.csv')
    assert len(fact)==con.execute('SELECT COUNT(*) FROM order_items').fetchone()[0]
    assert fact.order_item_id.is_unique
    assert fact.gross_sales.sum()==pytest.approx(metrics(con)['gross_sales_inr'],abs=.01)
    assert (tmp_path/'revenue.png').stat().st_size>1000

def test_deterministic(tmp_path):
    a=generate(tmp_path/'a.sqlite',100,11)
    b=generate(tmp_path/'b.sqlite',100,11)
    assert metrics(a)==metrics(b)
    assert a.execute('SELECT * FROM order_items').fetchall()==b.execute('SELECT * FROM order_items').fetchall()
    a.close(); b.close()

def test_no_delivered_orders(tmp_path):
    c=generate(tmp_path/'empty-delivered.sqlite',1,1)
    c.execute("UPDATE orders SET status='Cancelled'")
    assert metrics(c)['delivered_profit_margin'] is None
    c.close()


def test_packaged_sql_matches_documented_sql():
    from sales_analytics.cli import SQL_DIR
    root=Path(__file__).resolve().parents[1]
    for name in ('schema.sql','business_questions.sql'):
        assert (SQL_DIR/name).read_text()==(root/'sql'/name).read_text()
