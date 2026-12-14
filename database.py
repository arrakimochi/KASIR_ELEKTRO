"""
utils/database.py - Kelas Database untuk mengelola SQLite.
Menangani produk (products.db) dan transaksi/testimoni (database.db).
"""
import sqlite3
import json
import pandas as pd


class Database:
    """Kelas utama untuk semua operasi database."""

    def __init__(self, products_db="products.db", main_db="database.db"):
        self.products_db = products_db
        self.main_db = main_db
        self.init_products_db()
        self.init_main_db()

    # ==================== KONEKSI ====================
    def get_connection(self, db_path: str):
        """Membuat koneksi ke database."""
        conn = sqlite3.connect(db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    # ==================== INIT PRODUCTS DB ====================
    def init_products_db(self):
        """Membuat tabel products jika belum ada."""
        conn = self.get_connection(self.products_db)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                brand TEXT,
                category TEXT,
                price REAL NOT NULL,
                discount REAL DEFAULT 0,
                stock INTEGER DEFAULT 0,
                image_path TEXT,
                flash_sale INTEGER DEFAULT 0
            )
        """)
        conn.commit()
        conn.close()

    # ==================== CRUD PRODUCTS ====================
    def add_product(self, name, brand, category, price, discount, stock, image_path, flash_sale=0):
        conn = self.get_connection(self.products_db)
        c = conn.cursor()
        c.execute("""
            INSERT INTO products (name, brand, category, price, discount, stock, image_path, flash_sale)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, brand, category, price, discount, stock, image_path, flash_sale))
        conn.commit()
        conn.close()

    def get_products(self) -> pd.DataFrame:
        conn = self.get_connection(self.products_db)
        df = pd.read_sql_query("SELECT * FROM products", conn)
        conn.close()
        return df

    def get_product(self, product_id: int):
        conn = self.get_connection(self.products_db)
        df = pd.read_sql_query("SELECT * FROM products WHERE id=?", conn, params=(product_id,))
        conn.close()
        return df.iloc[0].to_dict() if not df.empty else None

    def update_product(self, product_id, name, brand, category, price, discount, stock, image_path, flash_sale):
        conn = self.get_connection(self.products_db)
        c = conn.cursor()
        c.execute("""
            UPDATE products SET name=?, brand=?, category=?, price=?, discount=?,
            stock=?, image_path=?, flash_sale=? WHERE id=?
        """, (name, brand, category, price, discount, stock, image_path, flash_sale, product_id))
        conn.commit()
        conn.close()

    def delete_product(self, product_id: int):
        conn = self.get_connection(self.products_db)
        c = conn.cursor()
        c.execute("DELETE FROM products WHERE id=?", (product_id,))
        conn.commit()
        conn.close()

    def update_stock(self, product_id: int, new_stock: int):
        conn = self.get_connection(self.products_db)
        c = conn.cursor()
        c.execute("UPDATE products SET stock=? WHERE id=?", (new_stock, product_id))
        conn.commit()
        conn.close()

    # ==================== INIT MAIN DB ====================
    def init_main_db(self):
        """Membuat tabel transaksi & testimoni."""
        conn = self.get_connection(self.main_db)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice TEXT,
                date TEXT,
                items TEXT,
                subtotal REAL,
                discount REAL,
                ppn REAL,
                grand_total REAL,
                payment_method TEXT,
                installment_months INTEGER,
                monthly_payment REAL,
                promo_code TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS testimonials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                rating INTEGER,
                comment TEXT,
                date TEXT
            )
        """)
        conn.commit()
        conn.close()

    # ==================== CRUD TRANSACTIONS ====================
    def add_transaction(self, invoice, date, items, subtotal, discount, ppn, grand_total,
                        payment_method, installment_months, monthly_payment, promo_code):
        conn = self.get_connection(self.main_db)
        c = conn.cursor()
        c.execute("""
            INSERT INTO transactions
            (invoice, date, items, subtotal, discount, ppn, grand_total,
             payment_method, installment_months, monthly_payment, promo_code)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (invoice, date, json.dumps(items), subtotal, discount, ppn, grand_total,
              payment_method, installment_months, monthly_payment, promo_code))
        conn.commit()
        conn.close()

    def get_transactions(self) -> pd.DataFrame:
        conn = self.get_connection(self.main_db)
        df = pd.read_sql_query("SELECT * FROM transactions ORDER BY id DESC", conn)
        conn.close()
        return df

    # ==================== CRUD TESTIMONIALS ====================
    def add_testimonial(self, name, rating, comment, date):
        conn = self.get_connection(self.main_db)
        c = conn.cursor()
        c.execute(
            "INSERT INTO testimonials (name, rating, comment, date) VALUES (?, ?, ?, ?)",
            (name, rating, comment, date),
        )
        conn.commit()
        conn.close()

    def get_testimonials(self) -> pd.DataFrame:
        conn = self.get_connection(self.main_db)
        df = pd.read_sql_query("SELECT * FROM testimonials ORDER BY id DESC", conn)
        conn.close()
        return df