import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta
import pandas as pd
import sqlite3
from typing import List, Dict, Tuple
import os
import numpy as np

class FinanceCharts:
    def __init__(self, db_path: str = "data/finance_tracker.db"):
        self.db_path = db_path
    
    def get_db_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_spending_by_category_pie_chart(self, month: str = None, year: int = None) -> plt.Figure:
        """Create a pie chart showing spending by category"""
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        # Get date range
        if month and year:
            # Get first and last day of the month
            date_obj = datetime.strptime(f"{year}-{month}-01", "%Y-%m-%d")
            if month == 'December':
                next_month = datetime(year + 1, 1, 1)
                start_date = date_obj
                end_date = next_month - timedelta(days=1)
            else:
                next_month = date_obj.replace(day=28) + timedelta(days=4)  # Get to next month
                start_date = date_obj
                end_date = next_month - timedelta(days=1)
            
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
        else:
            # Get current month
            current_date = datetime.now()
            start_date = current_date.replace(day=1)
            if current_date.month == 12:
                next_year = current_date.year + 1
                end_date = datetime(next_year, 1, 1) - timedelta(days=1)
            else:
                next_month = current_date.replace(day=28) + timedelta(days=4)
                end_date = next_month.replace(day=1) - timedelta(days=1)
            
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            year = current_date.year
        
        # Query spending by category
        cursor.execute('''
            SELECT c.name as category_name, SUM(t.amount) as total_amount
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.type = 'expense' 
            AND t.date BETWEEN ? AND ?
            GROUP BY c.name
            ORDER BY total_amount DESC
        ''', (start_date_str, end_date_str))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            # Create empty chart
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.text(0.5, 0.5, 'No data available', 
                   ha='center', va='center', fontsize=16, transform=ax.transAxes)
            ax.set_title('Spending by Category')
            return fig
        
        # Prepare data
        categories = [row['category_name'] for row in results]
        amounts = [row['total_amount'] for row in results]
        
        # Create pie chart
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Use different colors for each slice
        colors = plt.cm.Set3(range(len(categories)))
        wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%', 
                                         colors=colors, startangle=90)
        
        # Customize appearance
        ax.set_title(f'Spending by Category - {month} {year}' if month else 'Spending by Category')
        
        # Format currency in tooltips
        plt.setp(autotexts, size=10, weight='bold', color='white')
        
        return fig
    
    def create_income_vs_expenses_line_chart(self, months: int = 12) -> plt.Figure:
        """Create a line chart showing income vs expenses over time"""
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)  # Approximate months
        
        # Query monthly income and expenses
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', date) as month,
                SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) as income,
                SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) as expenses
            FROM transactions
            WHERE date BETWEEN ? AND ?
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month
        ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            # Create empty chart
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'No data available', 
                   ha='center', va='center', fontsize=16, transform=ax.transAxes)
            ax.set_title('Income vs Expenses Over Time')
            return fig
        
        # Prepare data
        months = [row['month'] for row in results]
        income = [row['income'] for row in results]
        expenses = [row['expenses'] for row in results]
        
        # Format dates for display
        formatted_months = [datetime.strptime(m, '%Y-%m').strftime('%b %Y') for m in months]
        
        # Create line chart
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.plot(formatted_months, income, label='Income', marker='o', color='green', linewidth=2)
        ax.plot(formatted_months, expenses, label='Expenses', marker='s', color='red', linewidth=2)
        
        # Customize chart
        ax.set_title('Income vs Expenses Over Time')
        ax.set_xlabel('Month')
        ax.set_ylabel('Amount ($)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Rotate x-axis labels for better readability
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Format y-axis as currency
        ax.yaxis.set_major_formatter('${x:,.0f}')
        
        plt.tight_layout()
        return fig
    
    def create_monthly_spending_bar_chart(self, year: int = None) -> plt.Figure:
        """Create a bar chart showing monthly spending for a year"""
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        if not year:
            year = datetime.now().year
        
        # Query monthly expenses
        cursor.execute('''
            SELECT 
                strftime('%m', date) as month_num,
                strftime('%Y-%m', date) as month,
                SUM(amount) as total_expenses
            FROM transactions
            WHERE type = 'expense'
            AND strftime('%Y', date) = ?
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month_num
        ''', (str(year),))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            # Create empty chart
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.text(0.5, 0.5, 'No data available', 
                   ha='center', va='center', fontsize=16, transform=ax.transAxes)
            ax.set_title(f'Monthly Spending - {year}')
            return fig
        
        # Prepare data
        months = [row['month'] for row in results]
        expenses = [row['total_expenses'] for row in results]
        
        # Format months for display
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        formatted_months = [month_names[int(m.split('-')[1]) - 1] for m in months]
        
        # Create bar chart
        fig, ax = plt.subplots(figsize=(12, 6))
        
        bars = ax.bar(formatted_months, expenses, color='#ff6b6b', alpha=0.7)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:,.0f}', ha='center', va='bottom')
        
        # Customize chart
        ax.set_title(f'Monthly Spending - {year}')
        ax.set_xlabel('Month')
        ax.set_ylabel('Amount ($)')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Format y-axis as currency
        ax.yaxis.set_major_formatter('${x:,.0f}')
        
        plt.tight_layout()
        return fig
    
    def create_category_trend_chart(self, category_name: str, months: int = 6) -> plt.Figure:
        """Create a line chart showing spending trends for a specific category"""
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        # Get category ID
        cursor.execute('SELECT id FROM categories WHERE name = ?', (category_name,))
        category_result = cursor.fetchone()
        
        if not category_result:
            conn.close()
            # Create empty chart
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'Category not found', 
                   ha='center', va='center', fontsize=16, transform=ax.transAxes)
            ax.set_title(f'Spending Trends - {category_name}')
            return fig
        
        category_id = category_result['id']
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)  # Approximate months
        
        # Query monthly spending for this category
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', date) as month,
                SUM(amount) as total_amount
            FROM transactions
            WHERE category_id = ?
            AND date BETWEEN ? AND ?
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month
        ''', (category_id, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            # Create empty chart
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'No data available', 
                   ha='center', va='center', fontsize=16, transform=ax.transAxes)
            ax.set_title(f'Spending Trends - {category_name}')
            return fig
        
        # Prepare data
        months = [row['month'] for row in results]
        amounts = [row['total_amount'] for row in results]
        
        # Format dates for display
        formatted_months = [datetime.strptime(m, '%Y-%m').strftime('%b %Y') for m in months]
        
        # Create line chart
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.plot(formatted_months, amounts, marker='o', color='#45b7d1', linewidth=2)
        
        # Add trend line
        if len(amounts) > 1:
            z = np.polyfit(range(len(amounts)), amounts, 1)
            p = np.poly1d(z)
            ax.plot(formatted_months, p(range(len(amounts))), 
                   color='red', linestyle='--', alpha=0.7, label='Trend')
            ax.legend()
        
        # Customize chart
        ax.set_title(f'Spending Trends - {category_name}')
        ax.set_xlabel('Month')
        ax.set_ylabel('Amount ($)')
        ax.grid(True, alpha=0.3)
        
        # Rotate x-axis labels for better readability
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Format y-axis as currency
        ax.yaxis.set_major_formatter('${x:,.0f}')
        
        plt.tight_layout()
        return fig
    
    def create_budget_vs_spending_chart(self, month: str = None, year: int = None) -> plt.Figure:
        """Create a bar chart comparing budgets vs actual spending"""
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        # Get date range
        if month and year:
            date_obj = datetime.strptime(f"{year}-{month}-01", "%Y-%m-%d")
            if month == 'December':
                next_month = datetime(year + 1, 1, 1)
                start_date = date_obj
                end_date = next_month - timedelta(days=1)
            else:
                next_month = date_obj.replace(day=28) + timedelta(days=4)
                start_date = date_obj
                end_date = next_month - timedelta(days=1)
            
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
        else:
            current_date = datetime.now()
            start_date = current_date.replace(day=1)
            if current_date.month == 12:
                next_year = current_date.year + 1
                end_date = datetime(next_year, 1, 1) - timedelta(days=1)
            else:
                next_month = current_date.replace(day=28) + timedelta(days=4)
                end_date = next_month.replace(day=1) - timedelta(days=1)
            
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            year = current_date.year
            month = current_date.strftime('%B')
        
        # Get budgets
        cursor.execute('''
            SELECT b.*, c.name as category_name
            FROM budgets b
            JOIN categories c ON b.category_id = c.id
            WHERE b.month = ? AND b.year = ?
        ''', (month, year))
        
        budgets = cursor.fetchall()
        
        if not budgets:
            conn.close()
            # Create empty chart
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'No budgets set', 
                   ha='center', va='center', fontsize=16, transform=ax.transAxes)
            ax.set_title(f'Budget vs Spending - {month} {year}')
            return fig
        
        # Get actual spending for each category
        categories = [b['category_name'] for b in budgets]
        budget_amounts = [b['amount'] for b in budgets]
        
        spent_amounts = []
        for category in categories:
            cursor.execute('''
                SELECT SUM(amount) as total_spent
                FROM transactions
                WHERE category_id = (SELECT id FROM categories WHERE name = ?)
                AND date BETWEEN ? AND ?
                AND type = 'expense'
            ''', (category, start_date_str, end_date_str))
            result = cursor.fetchone()
            spent_amounts.append(result['total_spent'] or 0)
        
        conn.close()
        
        # Create bar chart
        fig, ax = plt.subplots(figsize=(12, 6))
        x = range(len(categories))
        width = 0.35
        
        bars1 = ax.bar([i - width/2 for i in x], budget_amounts, width, 
                      label='Budget', color='lightblue', alpha=0.8)
        bars2 = ax.bar([i + width/2 for i in x], spent_amounts, width, 
                      label='Spent', color='lightcoral', alpha=0.8)
        
        # Add value labels
        for bar in bars1:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:,.0f}', ha='center', va='bottom', fontsize=8)
        
        for bar in bars2:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:,.0f}', ha='center', va='bottom', fontsize=8)
        
        # Customize chart
        ax.set_title(f'Budget vs Spending - {month} {year}')
        ax.set_xlabel('Category')
        ax.set_ylabel('Amount ($)')
        ax.set_xticks(x)
        ax.set_xticklabels(categories, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Format y-axis as currency
        ax.yaxis.set_major_formatter('${x:,.0f}')
        
        plt.tight_layout()
        return fig