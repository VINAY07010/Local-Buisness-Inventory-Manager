import pandas as pd
from schema import get_connection

# ── Products ──────────────────────────────────────────────────────────────────
def get_all_products():
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.*, v.name as vendor_name FROM products p
        LEFT JOIN vendors v ON p.vendor_id=v.id ORDER BY p.name
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_product_by_id(pid):
    conn = get_connection()
    r = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    conn.close()
    return dict(r) if r else None

def search_products(q):
    conn = get_connection()
    like = f"%{q}%"
    rows = conn.execute("""
        SELECT p.*, v.name as vendor_name FROM products p
        LEFT JOIN vendors v ON p.vendor_id=v.id
        WHERE p.name LIKE ? OR p.barcode LIKE ? OR p.category LIKE ?
        ORDER BY p.name
    """, (like, like, like)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_product(name, barcode, category, quantity, unit, unit_price,
                cost_price, reorder_level, vendor_id, expiry_date, description):
    conn = get_connection()
    try:
        conn.execute("""INSERT INTO products
            (name,barcode,category,quantity,unit,unit_price,cost_price,
             reorder_level,vendor_id,expiry_date,description)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (name, barcode or None, category, quantity, unit, unit_price,
             cost_price, reorder_level, vendor_id or None, expiry_date or None, description))
        conn.commit()
        return True, "Product added."
    except Exception as e:
        return False, "Barcode already exists." if "UNIQUE" in str(e) else str(e)
    finally:
        conn.close()

def update_product(pid, name, barcode, category, quantity, unit, unit_price,
                   cost_price, reorder_level, vendor_id, expiry_date, description):
    conn = get_connection()
    try:
        conn.execute("""UPDATE products SET name=?,barcode=?,category=?,quantity=?,unit=?,
            unit_price=?,cost_price=?,reorder_level=?,vendor_id=?,expiry_date=?,
            description=?,updated_at=datetime('now','localtime') WHERE id=?""",
            (name, barcode or None, category, quantity, unit, unit_price,
             cost_price, reorder_level, vendor_id or None, expiry_date or None, description, pid))
        conn.commit()
        return True, "Product updated."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def update_stock(pid, qty):
    conn = get_connection()
    conn.execute("UPDATE products SET quantity=?,updated_at=datetime('now','localtime') WHERE id=?", (qty, pid))
    conn.commit(); conn.close()

def delete_product(pid):
    conn = get_connection()
    conn.execute("DELETE FROM products WHERE id=?", (pid,))
    conn.commit(); conn.close()

def get_low_stock():
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.*, v.name as vendor_name FROM products p
        LEFT JOIN vendors v ON p.vendor_id=v.id
        WHERE p.quantity <= p.reorder_level ORDER BY p.quantity ASC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def bulk_import(df):
    conn = get_connection()
    ok, errors = 0, []
    for i, row in df.iterrows():
        try:
            conn.execute("""INSERT INTO products
                (name,barcode,category,quantity,unit,unit_price,cost_price,reorder_level,description)
                VALUES (?,?,?,?,?,?,?,?,?)
                ON CONFLICT(barcode) DO UPDATE SET
                quantity=excluded.quantity, unit_price=excluded.unit_price""",
                (str(row.get("name","")).strip(), str(row.get("barcode","")).strip() or None,
                 str(row.get("category","General")).strip(), float(row.get("quantity",0)),
                 str(row.get("unit","pcs")).strip(), float(row.get("unit_price",0)),
                 float(row.get("cost_price",0)), float(row.get("reorder_level",5)),
                 str(row.get("description","")).strip()))
            ok += 1
        except Exception as e:
            errors.append(f"Row {i+2}: {e}")
    conn.commit(); conn.close()
    return ok, errors

# ── Sales ─────────────────────────────────────────────────────────────────────
def record_sale(items, bill_number):
    conn = get_connection()
    try:
        for item in items:
            total = item["quantity"] * item["unit_price"]
            conn.execute("""INSERT INTO sales
                (bill_number,product_id,product_name,quantity,unit_price,total)
                VALUES (?,?,?,?,?,?)""",
                (bill_number, item["product_id"], item["product_name"],
                 item["quantity"], item["unit_price"], total))
            conn.execute("UPDATE products SET quantity=quantity-?,updated_at=datetime('now','localtime') WHERE id=?",
                         (item["quantity"], item["product_id"]))
        conn.commit()
        return True, "Sale recorded."
    except Exception as e:
        conn.rollback(); return False, str(e)
    finally:
        conn.close()

def get_sales_summary():
    conn = get_connection()
    def q(interval):
        return dict(conn.execute(f"""SELECT COALESCE(SUM(total),0) rev,
            COALESCE(SUM(quantity),0) units FROM sales
            WHERE sold_at >= datetime('now','{interval}','localtime')""").fetchone())
    today = dict(conn.execute("SELECT COALESCE(SUM(total),0) rev, COALESCE(SUM(quantity),0) units FROM sales WHERE date(sold_at)=date('now','localtime')").fetchone())
    week  = q("-7 days"); month = q("-30 days")
    conn.close()
    return today, week, month

def get_product_sales(pid):
    conn = get_connection()
    def q(interval):
        return dict(conn.execute(f"""SELECT COALESCE(SUM(quantity),0) units,
            COALESCE(SUM(total),0) rev FROM sales WHERE product_id=?
            AND sold_at >= datetime('now','{interval}','localtime')""", (pid,)).fetchone())
    today = dict(conn.execute("SELECT COALESCE(SUM(quantity),0) units, COALESCE(SUM(total),0) rev FROM sales WHERE product_id=? AND date(sold_at)=date('now','localtime')", (pid,)).fetchone())
    week = q("-7 days"); month = q("-30 days")
    conn.close()
    return today, week, month

def get_daily_chart(days=7):
    conn = get_connection()
    rows = conn.execute("""SELECT date(sold_at,'localtime') date,
        SUM(total) revenue, SUM(quantity) units FROM sales
        WHERE sold_at >= datetime('now',?,'localtime')
        GROUP BY date(sold_at,'localtime') ORDER BY date""", (f"-{days} days",)).fetchall()
    conn.close()
    return pd.DataFrame([dict(r) for r in rows]) if rows else pd.DataFrame()

def get_top_products(days=30, n=10):
    conn = get_connection()
    rows = conn.execute("""SELECT product_name,SUM(quantity) units,SUM(total) revenue
        FROM sales WHERE sold_at >= datetime('now',?,'localtime')
        GROUP BY product_name ORDER BY revenue DESC LIMIT ?""", (f"-{days} days", n)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_sales_export(days=30):
    conn = get_connection()
    df = pd.read_sql_query("""SELECT bill_number,product_name,quantity,unit_price,total,sold_at
        FROM sales WHERE sold_at >= datetime('now',?,'localtime')
        ORDER BY sold_at DESC""", conn, params=(f"-{days} days",))
    conn.close()
    return df

def get_bills(days=30):
    conn = get_connection()
    rows = conn.execute("""SELECT bill_number, SUM(total) total,
        GROUP_CONCAT(product_name||' x'||CAST(quantity as int), ', ') items,
        COUNT(*) line_count, sold_at FROM sales
        WHERE sold_at >= datetime('now',?,'localtime')
        GROUP BY bill_number ORDER BY sold_at DESC""", (f"-{days} days",)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_bill_items(bill_number):
    conn = get_connection()
    rows = conn.execute("""SELECT product_name,quantity,unit_price,total FROM sales
        WHERE bill_number=? ORDER BY rowid""", (bill_number,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ── Vendors ───────────────────────────────────────────────────────────────────
def get_all_vendors():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM vendors ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_vendor(name, phone, email, category, notes):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO vendors (name,phone,email,category,notes) VALUES (?,?,?,?,?)",
                     (name, phone, email, category, notes))
        conn.commit(); return True, "Vendor added."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def update_vendor(vid, name, phone, email, category, notes):
    conn = get_connection()
    conn.execute("UPDATE vendors SET name=?,phone=?,email=?,category=?,notes=? WHERE id=?",
                 (name, phone, email, category, notes, vid))
    conn.commit(); conn.close()

def delete_vendor(vid):
    conn = get_connection()
    conn.execute("DELETE FROM vendors WHERE id=?", (vid,))
    conn.commit(); conn.close()

# ── Purchase Orders ───────────────────────────────────────────────────────────
def add_purchase(vendor_id, product_id, product_name, quantity, cost_price):
    conn = get_connection()
    conn.execute("""INSERT INTO purchase_orders
        (vendor_id,product_id,product_name,quantity,cost_price,total_cost)
        VALUES (?,?,?,?,?,?)""",
        (vendor_id, product_id, product_name, quantity, cost_price, quantity*cost_price))
    conn.execute("UPDATE products SET quantity=quantity+?,updated_at=datetime('now','localtime') WHERE id=?",
                 (quantity, product_id))
    conn.commit(); conn.close()

def get_purchases(days=30):
    conn = get_connection()
    rows = conn.execute("""SELECT po.*,v.name vendor_name FROM purchase_orders po
        LEFT JOIN vendors v ON po.vendor_id=v.id
        WHERE po.ordered_at >= datetime('now',?,'localtime')
        ORDER BY po.ordered_at DESC""", (f"-{days} days",)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ── Exports ───────────────────────────────────────────────────────────────────
def export_products_df():
    conn = get_connection()
    df = pd.read_sql_query("""SELECT p.name,p.barcode,p.category,p.quantity,p.unit,
        p.unit_price,p.cost_price,p.reorder_level,v.name vendor,p.expiry_date,p.description
        FROM products p LEFT JOIN vendors v ON p.vendor_id=v.id ORDER BY p.name""", conn)
    conn.close()
    return df
