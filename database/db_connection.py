import sqlite3
import os
from tkinter import messagebox
from pathlib import Path


class DBConnection:
    def __init__(self):
        self.db_path = Path(__file__).parent.parent / "inventory.db"
        self.connection = None
        self.timeout = 30

    def connect(self):
        """Establish DB connection"""
        try:
            self.connection = sqlite3.connect(
                self.db_path,
                timeout=self.timeout,
                check_same_thread=False,
                isolation_level=None
            )
            self.connection.execute("PRAGMA journal_mode=WAL")
            return self.connection
        except sqlite3.Error as e:
            messagebox.showerror(
                "DB Error", f"A connection couldn't be established: {e}")
            return None

    def close(self):
        """Close connection safely"""
        if self.connection:
            try:
                self.connection.close()
            except:
                pass
            finally:
                self.connection = None

    def initialize_db(self):
        """Create tables if they don't exist"""
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.execute("PRAGMA synchronous=NORMAL")
                cursor.execute("PRAGMA foreign_keys=ON")

                cursor.execute("""
                                CREATE TABLE IF NOT EXISTS products (
                                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                                    name TEXT NOT NULL,
                                    description TEXT,
                                    category TEXT,
                                    price REAL NOT NULL,
                                    stock INTEGER NOT NULL,
                                    min_stock INTEGER DEFAULT 0,
                                    barcode TEXT UNIQUE,
                                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                                )
                            """)

                cursor.execute("""
                                CREATE TABLE IF NOT EXISTS inventory_movements (
                                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                                    product_id INTEGER NOT NULL,
                                    type TEXT CHECK(type IN ('ENTRY', 'EXIT')),
                                    quantity INTEGER NOT NULL,
                                    previous_stock INTEGER DEFAULT 0 NOT NULL,
                                    new_stock INTEGER NOT NULL,
                                    reason TEXT,
                                    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                                    FOREIGN KEY (product_id) REFERENCES products(id)
                                )
                            """)

                conn.commit()
            except sqlite3.Error as e:
                messagebox.showerror(
                    "DB error", f"DB couldn't be initialized: {e}")
            finally:
                conn.close()
