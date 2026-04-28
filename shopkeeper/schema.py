import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), "shopkeeper.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            shop_name     TEXT NOT NULL,
            owner_name    TEXT NOT NULL,
            username      TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'admin',
            created_at    TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS vendors (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            phone      TEXT,
            email      TEXT,
            category   TEXT,
            notes      TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS products (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            barcode       TEXT UNIQUE,
            category      TEXT,
            quantity      REAL DEFAULT 0,
            unit          TEXT DEFAULT 'pcs',
            unit_price    REAL DEFAULT 0,
            cost_price    REAL DEFAULT 0,
            reorder_level REAL DEFAULT 5,
            vendor_id     INTEGER REFERENCES vendors(id) ON DELETE SET NULL,
            expiry_date   TEXT,
            description   TEXT,
            created_at    TEXT DEFAULT (datetime('now','localtime')),
            updated_at    TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS sales (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            bill_number  TEXT,
            product_id   INTEGER REFERENCES products(id) ON DELETE SET NULL,
            product_name TEXT,
            quantity     REAL NOT NULL,
            unit_price   REAL NOT NULL,
            total        REAL NOT NULL,
            sold_at      TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor_id    INTEGER REFERENCES vendors(id) ON DELETE SET NULL,
            product_id   INTEGER REFERENCES products(id) ON DELETE SET NULL,
            product_name TEXT,
            quantity     REAL NOT NULL,
            cost_price   REAL DEFAULT 0,
            total_cost   REAL DEFAULT 0,
            ordered_at   TEXT DEFAULT (datetime('now','localtime'))
        );
    """)
    conn.commit()
    conn.close()

def has_users():
    conn = get_connection()
    n = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return n > 0
