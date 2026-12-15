import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple

class Database:
    def __init__(self, db_path: str = "data/finance_tracker.db"):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Establish connection to SQLite database"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    
    def create_tables(self):
        """Create all necessary database tables"""
        # Categories table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                type TEXT NOT NULL CHECK (type IN ('income', 'expense')),
                color TEXT DEFAULT '#007acc'
            )
        ''')
        
        # Transactions table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                description TEXT NOT NULL,
                category_id INTEGER,
                date TEXT NOT NULL,
                type TEXT NOT NULL CHECK (type IN ('income', 'expense')),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # Budgets table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                month TEXT NOT NULL,
                year INTEGER NOT NULL,
                UNIQUE(category_id, month, year),
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # Recurring transactions table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS recurring_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                description TEXT NOT NULL,
                category_id INTEGER,
                frequency TEXT NOT NULL CHECK (frequency IN ('weekly', 'biweekly', 'monthly', 'yearly')),
                start_date TEXT NOT NULL,
                end_date TEXT,
                last_processed TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        self.conn.commit()
    
    def add_category(self, name: str, type: str = 'expense', color: str = '#007acc') -> int:
        """Add a new category"""
        try:
            self.cursor.execute('''
                INSERT INTO categories (name, type, color)
                VALUES (?, ?, ?)
            ''', (name, type, color))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            return None  # Category already exists
    
    def get_categories(self, type: str = None) -> List[Dict]:
        """Get all categories, optionally filtered by type"""
        if type:
            self.cursor.execute('''
                SELECT * FROM categories WHERE type = ?
                ORDER BY name
            ''', (type,))
        else:
            self.cursor.execute('SELECT * FROM categories ORDER BY name')
        
        rows = self.cursor.fetchall()
        return [{'id': row[0], 'name': row[1], 'type': row[2], 'color': row[3]} for row in rows]
    
    def add_transaction(self, amount: float, description: str, category_id: int, 
                       date: str = None, type: str = 'expense') -> int:
        """Add a new transaction"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        self.cursor.execute('''
            INSERT INTO transactions (amount, description, category_id, date, type)
            VALUES (?, ?, ?, ?, ?)
        ''', (amount, description, category_id, date, type))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_transactions(self, start_date: str = None, end_date: str = None, 
                       category_id: int = None, type: str = None) -> List[Dict]:
        """Get transactions with optional filters"""
        query = 'SELECT t.*, c.name as category_name FROM transactions t LEFT JOIN categories c ON t.category_id = c.id WHERE 1=1'
        params = []
        
        if start_date:
            query += ' AND t.date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND t.date <= ?'
            params.append(end_date)
        
        if category_id:
            query += ' AND t.category_id = ?'
            params.append(category_id)
        
        if type:
            query += ' AND t.type = ?'
            params.append(type)
        
        query += ' ORDER BY t.date DESC'
        
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        return [{'id': row[0], 'amount': row[1], 'description': row[2], 'category_id': row[3], 'date': row[4], 'type': row[5], 'category_name': row[6]} for row in rows]
    
    def update_transaction(self, transaction_id: int, amount: float = None, 
                          description: str = None, category_id: int = None, 
                          date: str = None, type: str = None) -> bool:
        """Update an existing transaction"""
        fields = []
        params = []
        
        if amount is not None:
            fields.append('amount = ?')
            params.append(amount)
        
        if description is not None:
            fields.append('description = ?')
            params.append(description)
        
        if category_id is not None:
            fields.append('category_id = ?')
            params.append(category_id)
        
        if date is not None:
            fields.append('date = ?')
            params.append(date)
        
        if type is not None:
            fields.append('type = ?')
            params.append(type)
        
        if not fields:
            return False
        
        params.append(transaction_id)
        query = f'UPDATE transactions SET {", ".join(fields)} WHERE id = ?'
        
        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    def delete_transaction(self, transaction_id: int) -> bool:
        """Delete a transaction"""
        self.cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    def add_budget(self, category_id: int, amount: float, month: str, year: int) -> int:
        """Add a monthly budget for a category"""
        try:
            self.cursor.execute('''
                INSERT INTO budgets (category_id, amount, month, year)
                VALUES (?, ?, ?, ?)
            ''', (category_id, amount, month, year))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            return None  # Budget already exists for this category/month/year
    
    def get_budgets(self, month: str = None, year: int = None) -> List[Dict]:
        """Get budgets with optional filters"""
        query = '''
            SELECT b.*, c.name as category_name 
            FROM budgets b 
            LEFT JOIN categories c ON b.category_id = c.id 
            WHERE 1=1
        '''
        params = []
        
        if month:
            query += ' AND b.month = ?'
            params.append(month)
        
        if year:
            query += ' AND b.year = ?'
            params.append(year)
        
        query += ' ORDER BY c.name'
        
        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()