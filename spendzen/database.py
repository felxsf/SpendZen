import sqlite3
from datetime import datetime
import os

class DatabaseManager:
    def __init__(self, db_name="spendzen.db"):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.init_db()

    def connect(self):
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()

    def disconnect(self):
        if self.conn:
            self.conn.commit()
            self.conn.close()

    def init_db(self):
        self.connect()
        # Create Categories Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                budget REAL DEFAULT 0.0
            )
        ''')
        # Create Expenses Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                concept TEXT NOT NULL,
                amount REAL NOT NULL,
                category_id INTEGER,
                date TEXT NOT NULL,
                notes TEXT,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # Insert default categories if empty
        self.cursor.execute('SELECT count(*) FROM categories')
        if self.cursor.fetchone()[0] == 0:
            default_categories = [
                ("Alimentación", 0),
                ("Transporte", 0),
                ("Vivienda", 0),
                ("Entretenimiento", 0),
                ("Salud", 0),
                ("Otros", 0)
            ]
            self.cursor.executemany('INSERT INTO categories (name, budget) VALUES (?, ?)', default_categories)
            
        self.disconnect()

    def execute_query(self, query, params=()):
        self.connect()
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return self.cursor
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            raise e
        finally:
            # Note: We keep connection open for fetch operations usually, 
            # but for this simple app, we might want to handle it differently 
            # or rely on the fact that execute_query commits.
            # For fetch, we need to return results before closing.
            pass

    def fetch_all(self, query, params=()):
        self.connect()
        self.cursor.execute(query, params)
        results = self.cursor.fetchall()
        self.disconnect()
        return results

    def fetch_one(self, query, params=()):
        self.connect()
        self.cursor.execute(query, params)
        result = self.cursor.fetchone()
        self.disconnect()
        return result
