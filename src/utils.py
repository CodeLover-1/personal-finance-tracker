import csv
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

class RecurringExpenses:
    def __init__(self, db):
        self.db = db
    
    def add_recurring_transaction(self, amount: float, description: str, category_id: int, 
                                frequency: str, start_date: str, end_date: str = None) -> int:
        """Add a recurring transaction"""
        cursor = self.db.cursor
        cursor.execute('''
            INSERT INTO recurring_transactions 
            (amount, description, category_id, frequency, start_date, end_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (amount, description, category_id, frequency, start_date, end_date))
        self.db.conn.commit()
        return cursor.lastrowid
    
    def process_recurring_transactions(self) -> List[Dict]:
        """Process all recurring transactions that need to be added"""
        cursor = self.db.cursor
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Get recurring transactions that need processing
        cursor.execute('''
            SELECT * FROM recurring_transactions 
            WHERE (end_date IS NULL OR end_date >= ?)
            AND (last_processed IS NULL OR last_processed < ?)
            ORDER BY start_date
        ''', (today, today))
        
        recurring_transactions = cursor.fetchall()
        
        processed_transactions = []
        
        for recurring in recurring_transactions:
            # Calculate next date based on frequency
            next_date = self.calculate_next_date(recurring['start_date'], recurring['frequency'])
            
            if next_date and (not recurring['end_date'] or next_date <= recurring['end_date']):
                # Add transaction
                transaction_id = self.db.add_transaction(
                    amount=recurring['amount'],
                    description=recurring['description'],
                    category_id=recurring['category_id'],
                    date=next_date,
                    type='expense'
                )
                
                # Update last processed date
                cursor.execute('''
                    UPDATE recurring_transactions 
                    SET last_processed = ? 
                    WHERE id = ?
                ''', (today, recurring['id']))
                
                processed_transactions.append({
                    'recurring_id': recurring['id'],
                    'transaction_id': transaction_id,
                    'date': next_date,
                    'amount': recurring['amount'],
                    'description': recurring['description']
                })
        
        self.db.conn.commit()
        return processed_transactions
    
    def calculate_next_date(self, start_date: str, frequency: str) -> Optional[str]:
        """Calculate the next date for a recurring transaction"""
        current_date = datetime.now()
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        
        # Calculate difference in days
        days_diff = (current_date - start_dt).days
        
        if frequency == 'weekly':
            next_date = start_dt + timedelta(days=7 * (days_diff // 7 + 1))
        elif frequency == 'biweekly':
            next_date = start_dt + timedelta(days=14 * (days_diff // 14 + 1))
        elif frequency == 'monthly':
            # Add months by changing the day to the same day of the month
            year = current_date.year
            month = current_date.month + 1
            if month > 12:
                month = 1
                year += 1
            
            # Try to keep the same day, but cap it at the last day of the month
            try:
                next_date = datetime(year, month, start_dt.day)
            except ValueError:
                # If the day doesn't exist in the month (e.g., Feb 30), use last day of month
                if month == 12:
                    next_date = datetime(year + 1, 1, 1) - timedelta(days=1)
                else:
                    next_date = datetime(year, month + 1, 1) - timedelta(days=1)
        elif frequency == 'yearly':
            next_date = datetime(start_dt.year + (current_date.year - start_dt.year + 1), 
                               start_dt.month, start_dt.day)
        else:
            return None
        
        # Only return dates that are today or in the future
        if next_date >= current_date:
            return next_date.strftime('%Y-%m-%d')
        return None
    
    def get_recurring_transactions(self) -> List[Dict]:
        """Get all recurring transactions"""
        cursor = self.db.cursor
        cursor.execute('''
            SELECT r.*, c.name as category_name 
            FROM recurring_transactions r 
            LEFT JOIN categories c ON r.category_id = c.id 
            ORDER BY r.start_date
        ''')
        return [dict(row) for row in cursor.fetchall()]

class CSVManager:
    def __init__(self, db):
        self.db = db
    
    def export_transactions_to_csv(self, file_path: str = None, start_date: str = None, 
                                 end_date: str = None, category_id: int = None, 
                                 type: str = None) -> bool:
        """Export transactions to CSV file"""
        if not file_path:
            # Default to downloads folder with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_path = os.path.join(os.path.expanduser('~'), 'Downloads', f'finance_export_{timestamp}.csv')
        
        # Get transactions with filters
        transactions = self.db.get_transactions(start_date=start_date, end_date=end_date, 
                                              category_id=category_id, type=type)
        
        if not transactions:
            return False
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'date', 'description', 'category', 'amount', 'type']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for transaction in transactions:
                    writer.writerow({
                        'id': transaction['id'],
                        'date': transaction['date'],
                        'description': transaction['description'],
                        'category': transaction['category_name'] or 'Uncategorized',
                        'amount': transaction['amount'],
                        'type': transaction['type']
                    })
            
            return True
        except Exception:
            return False
    
    def import_transactions_from_csv(self, file_path: str) -> Dict[str, int]:
        """Import transactions from CSV file"""
        results = {'total': 0, 'imported': 0, 'skipped': 0, 'errors': []}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row in reader:
                    try:
                        results['total'] += 1
                        
                        # Parse required fields
                        amount = float(row['amount'])
                        description = row['description'].strip()
                        date = row['date']
                        type = row['type'].lower()
                        
                        # Validate
                        if amount <= 0 or not description:
                            results['skipped'] += 1
                            continue
                        
                        # Find category by name
                        category_id = None
                        if 'category' in row and row['category']:
                            categories = self.db.get_categories(type=type)
                            for category in categories:
                                if category['name'].lower() == row['category'].lower():
                                    category_id = category['id']
                                    break
                        
                        if not category_id:
                            results['skipped'] += 1
                            results['errors'].append(f"Category not found for: {row.get('description', 'Unknown')}")
                            continue
                        
                        # Add transaction
                        self.db.add_transaction(amount, description, category_id, date, type)
                        results['imported'] += 1
                        
                    except (ValueError, KeyError) as e:
                        results['skipped'] += 1
                        results['errors'].append(f"Error importing row: {row.get('description', 'Unknown')} - {str(e)}")
                        continue
        
        except Exception as e:
            results['errors'].append(f"File read error: {str(e)}")
        
        return results

class FinancialReports:
    def __init__(self, db):
        self.db = db
    
    def generate_monthly_report(self, year: int, month: str) -> Dict:
        """Generate a monthly financial report"""
        # Get first and last day of the month
        if month == 'December':
            start_date = f"{year}-12-01"
            end_date = f"{year+1}-01-01"
        else:
            next_month = datetime.strptime(f"{year}-{month}-01", "%Y-%m-%d").replace(day=28) + timedelta(days=4)
            start_date = f"{year}-{month}-01"
            end_date = next_date.strftime('%Y-%m-01')
        
        # Get transactions
        transactions = self.db.get_transactions(start_date=start_date, end_date=end_date)
        
        # Calculate totals
        total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
        total_expenses = sum(t['amount'] for t in transactions if t['type'] == 'expense')
        
        # Group by category
        category_totals = {}
        for transaction in transactions:
            category_name = transaction['category_name'] or 'Uncategorized'
            if category_name not in category_totals:
                category_totals[category_name] = {'income': 0, 'expenses': 0}
            
            if transaction['type'] == 'income':
                category_totals[category_name]['income'] += transaction['amount']
            else:
                category_totals[category_name]['expenses'] += transaction['amount']
        
        return {
            'year': year,
            'month': month,
            'total_income': total_income,
            'total_expenses': total_expenses,
            'net_balance': total_income - total_expenses,
            'category_totals': category_totals,
            'transaction_count': len(transactions)
        }
    
    def generate_spending_trends(self, months: int = 6) -> Dict:
        """Generate spending trends report"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        # Get monthly expenses
        cursor = self.db.cursor
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', date) as month,
                SUM(amount) as total_expenses
            FROM transactions
            WHERE type = 'expense'
            AND date BETWEEN ? AND ?
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month
        ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        monthly_expenses = cursor.fetchall()
        
        # Get category trends
        cursor.execute('''
            SELECT 
                c.name as category_name,
                strftime('%Y-%m', t.date) as month,
                SUM(t.amount) as total_amount
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.type = 'expense'
            AND t.date BETWEEN ? AND ?
            GROUP BY c.name, strftime('%Y-%m', t.date)
            ORDER BY c.name, month
        ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        category_trends = cursor.fetchall()
        
        return {
            'period_months': months,
            'monthly_expenses': monthly_expenses,
            'category_trends': category_trends,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d')
        }