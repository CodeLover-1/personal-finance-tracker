"""
Simple version of Personal Finance Tracker
To help identify and fix issues
"""

import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
from datetime import datetime
import sys
import os

# Add the src directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Database
from charts import FinanceCharts
from utils import RecurringExpenses, CSVManager, FinancialReports

class SimpleFinanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Application settings
        self.title("Simple Personal Finance Tracker")
        self.geometry("1000x700")
        
        # Initialize database and utilities
        self.db = Database()
        self.recurring_expenses = RecurringExpenses(self.db)
        self.csv_manager = CSVManager(self.db)
        self.financial_reports = FinancialReports(self.db)
        self.charts = FinanceCharts()
        
        # Setup UI
        self.setup_ui()
        
        # Load initial data
        self.refresh_transactions()
        
    def setup_ui(self):
        """Setup the main user interface"""
        # Create main layout
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create header
        header_frame = ctk.CTkFrame(self.main_frame)
        header_frame.pack(fill='x', pady=(0, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Simple Personal Finance Tracker",
            font=("Arial", 24, "bold")
        )
        title_label.pack(pady=10)
        
        # Create tabs
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self.transactions_tab = ttk.Frame(self.notebook)
        self.categories_tab = ttk.Frame(self.notebook)
        self.dashboard_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.transactions_tab, text="Transactions")
        self.notebook.add(self.categories_tab, text="Categories")
        self.notebook.add(self.dashboard_tab, text="Dashboard")
        
        # Setup tabs
        self.setup_transactions_tab()
        self.setup_categories_tab()
        self.setup_dashboard_tab()
    
    def setup_transactions_tab(self):
        """Setup the transactions management tab"""
        # Create frames
        left_frame = ctk.CTkFrame(self.transactions_tab)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        right_frame = ctk.CTkFrame(self.transactions_tab)
        right_frame.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        # Transaction form
        form_frame = ctk.CTkFrame(left_frame)
        form_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(form_frame, text="Add Transaction", font=("Arial", 18, "bold")).pack(pady=(10, 20))
        
        # Amount
        amount_frame = ctk.CTkFrame(form_frame)
        amount_frame.pack(fill='x', pady=5)
        ctk.CTkLabel(amount_frame, text="Amount:").pack(side='left', padx=5)
        self.amount_entry = ctk.CTkEntry(amount_frame, placeholder_text="0.00")
        self.amount_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Description
        desc_frame = ctk.CTkFrame(form_frame)
        desc_frame.pack(fill='x', pady=5)
        ctk.CTkLabel(desc_frame, text="Description:").pack(side='left', padx=5)
        self.description_entry = ctk.CTkEntry(desc_frame, placeholder_text="Transaction description")
        self.description_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Date
        date_frame = ctk.CTkFrame(form_frame)
        date_frame.pack(fill='x', pady=5)
        ctk.CTkLabel(date_frame, text="Date:").pack(side='left', padx=5)
        self.date_entry = ctk.CTkEntry(date_frame, placeholder_text="YYYY-MM-DD")
        self.date_entry.pack(side='left', padx=5, fill='x', expand=True)
        self.date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Type
        type_frame = ctk.CTkFrame(form_frame)
        type_frame.pack(fill='x', pady=5)
        ctk.CTkLabel(type_frame, text="Type:").pack(side='left', padx=5)
        self.type_var = tk.StringVar(value="expense")
        ctk.CTkRadioButton(type_frame, text="Expense", variable=self.type_var, value="expense").pack(side='left', padx=5)
        ctk.CTkRadioButton(type_frame, text="Income", variable=self.type_var, value="income").pack(side='left', padx=5)
        
        # Category
        cat_frame = ctk.CTkFrame(form_frame)
        cat_frame.pack(fill='x', pady=5)
        ctk.CTkLabel(cat_frame, text="Category:").pack(side='left', padx=5)
        self.category_var = tk.StringVar()
        self.category_combo = ctk.CTkComboBox(cat_frame, variable=self.category_var, state='readonly')
        self.category_combo.pack(side='left', padx=5, fill='x', expand=True)
        
        # Add button
        add_button = ctk.CTkButton(form_frame, text="Add Transaction", command=self.add_transaction)
        add_button.pack(pady=20)
        
        # Transactions list
        list_frame = ctk.CTkFrame(right_frame)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        ctk.CTkLabel(list_frame, text="Recent Transactions", font=("Arial", 18, "bold")).pack(pady=(10, 20))
        
        # Create treeview
        columns = ('ID', 'Date', 'Description', 'Amount', 'Type')
        self.transactions_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.transactions_tree.heading(col, text=col)
            self.transactions_tree.column(col, width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.transactions_tree.yview)
        self.transactions_tree.configure(yscrollcommand=scrollbar.set)
        
        self.transactions_tree.pack(side='left', fill='both', expand=True, padx=(10, 0))
        scrollbar.pack(side='right', fill='y', padx=(0, 10))
        
        # Status label
        self.status_label = ctk.CTkLabel(form_frame, text="", text_color="green")
        self.status_label.pack(pady=10)
    
    def setup_categories_tab(self):
        """Setup the categories management tab"""
        frame = ctk.CTkFrame(self.categories_tab)
        frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame, text="Categories", font=("Arial", 18, "bold")).pack(pady=(10, 20))
        
        # Categories list
        columns = ('Name', 'Type', 'Color')
        self.categories_tree = ttk.Treeview(frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.categories_tree.heading(col, text=col)
            self.categories_tree.column(col, width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.categories_tree.yview)
        self.categories_tree.configure(yscrollcommand=scrollbar.set)
        
        self.categories_tree.pack(side='left', fill='both', expand=True, padx=(10, 0))
        scrollbar.pack(side='right', fill='y', padx=(0, 10))
        
        # Add category button
        add_button = ctk.CTkButton(frame, text="Add Category", command=self.add_category_dialog)
        add_button.pack(pady=10)
        
        # Initialize categories
        self.refresh_categories()
    
    def setup_dashboard_tab(self):
        """Setup the dashboard tab"""
        frame = ctk.CTkFrame(self.dashboard_tab)
        frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame, text="Dashboard Summary", font=("Arial", 18, "bold")).pack(pady=(10, 20))
        
        # Summary cards
        cards_frame = ctk.CTkFrame(frame)
        cards_frame.pack(fill='x', pady=20)
        
        # Income card
        income_card = ctk.CTkFrame(cards_frame, width=200, height=100)
        income_card.grid(row=0, column=0, padx=10, pady=10)
        income_card.grid_propagate(False)
        ctk.CTkLabel(income_card, text="Total Income", font=("Arial", 12, "bold")).pack(pady=5)
        self.income_label = ctk.CTkLabel(income_card, text="$0.00", font=("Arial", 16))
        self.income_label.pack(pady=5)
        
        # Expense card
        expense_card = ctk.CTkFrame(cards_frame, width=200, height=100)
        expense_card.grid(row=0, column=1, padx=10, pady=10)
        expense_card.grid_propagate(False)
        ctk.CTkLabel(expense_card, text="Total Expenses", font=("Arial", 12, "bold")).pack(pady=5)
        self.expense_label = ctk.CTkLabel(expense_card, text="$0.00", font=("Arial", 16))
        self.expense_label.pack(pady=5)
        
        # Balance card
        balance_card = ctk.CTkFrame(cards_frame, width=200, height=100)
        balance_card.grid(row=0, column=2, padx=10, pady=10)
        balance_card.grid_propagate(False)
        ctk.CTkLabel(balance_card, text="Net Balance", font=("Arial", 12, "bold")).pack(pady=5)
        self.balance_label = ctk.CTkLabel(balance_card, text="$0.00", font=("Arial", 16))
        self.balance_label.pack(pady=5)
        
        # Refresh dashboard
        self.refresh_dashboard()
    
    def add_transaction(self):
        """Add a new transaction"""
        try:
            # Get form values
            amount = float(self.amount_entry.get())
            description = self.description_entry.get().strip()
            date = self.date_entry.get().strip()
            transaction_type = self.type_var.get()
            category_name = self.category_var.get()
            
            # Validate
            if not description:
                messagebox.showerror("Error", "Please enter a description")
                return
            
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            
            if not date:
                messagebox.showerror("Error", "Please enter a date")
                return
            
            # Get category ID
            categories = self.db.get_categories(type=transaction_type)
            category_id = None
            for category in categories:
                if category['name'] == category_name:
                    category_id = category['id']
                    break
            
            if category_id is None:
                messagebox.showerror("Error", "Please select a valid category")
                return
            
            # Add transaction
            self.db.add_transaction(amount, description, category_id, date, transaction_type)
            
            # Clear form
            self.amount_entry.delete(0, 'end')
            self.description_entry.delete(0, 'end')
            self.date_entry.delete(0, 'end')
            self.date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
            
            # Refresh lists
            self.refresh_transactions()
            self.refresh_dashboard()
            
            self.status_label.configure(text="Transaction added successfully!")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"Error adding transaction: {str(e)}")
    
    def add_category_dialog(self):
        """Show dialog to add new category"""
        dialog = tk.Toplevel(self)
        dialog.title("Add Category")
        dialog.geometry("400x300")
        
        # Form fields
        ctk.CTkLabel(dialog, text="Category Name:").pack(pady=(20, 5))
        name_entry = ctk.CTkEntry(dialog, placeholder_text="Enter category name")
        name_entry.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(dialog, text="Type:").pack(pady=(20, 5))
        type_var = tk.StringVar(value="expense")
        type_frame = ctk.CTkFrame(dialog)
        type_frame.pack(pady=5, padx=20, fill='x')
        ctk.CTkRadioButton(type_frame, text="Expense", variable=type_var, value="expense").pack(side='left', padx=10)
        ctk.CTkRadioButton(type_frame, text="Income", variable=type_var, value="income").pack(side='left', padx=10)
        
        def save_category():
            name = name_entry.get().strip()
            type = type_var.get()
            
            if not name:
                messagebox.showerror("Error", "Please enter a category name")
                return
            
            # Add category to database
            category_id = self.db.add_category(name, type, "#007acc")
            
            if category_id:
                messagebox.showinfo("Success", "Category added successfully!")
                self.refresh_categories()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Category already exists!")
        
        # Save button
        save_button = ctk.CTkButton(dialog, text="Save Category", command=save_category)
        save_button.pack(pady=20)
    
    def refresh_transactions(self):
        """Refresh the transactions list"""
        # Clear existing items
        for item in self.transactions_tree.get_children():
            self.transactions_tree.delete(item)
        
        # Get transactions
        transactions = self.db.get_transactions()
        
        # Add transactions to tree
        for transaction in transactions:
            values = (
                transaction['id'],
                transaction['date'],
                transaction['description'],
                f"${transaction['amount']:.2f}",
                transaction['type'].capitalize()
            )
            self.transactions_tree.insert('', 'end', values=values)
    
    def refresh_categories(self):
        """Refresh the categories list and combo box"""
        # Clear existing items
        for item in self.categories_tree.get_children():
            self.categories_tree.delete(item)
        
        # Clear combo box
        self.category_combo.configure(values=[])
        
        # Get categories based on transaction type
        categories = self.db.get_categories(type=self.type_var.get())
        
        # Add categories to tree and combo box
        category_names = []
        for category in categories:
            self.categories_tree.insert('', 'end', values=(
                category['name'],
                category['type'].capitalize(),
                category['color']
            ))
            category_names.append(category['name'])
        
        # Update combo box
        self.category_combo.configure(values=category_names)
        if category_names:
            self.category_combo.set(category_names[0])
    
    def refresh_dashboard(self):
        """Refresh dashboard summary cards"""
        # Get current month's transactions
        current_date = datetime.now()
        start_date = current_date.strftime('%Y-%m-01')
        
        # Get transactions for current month
        transactions = self.db.get_transactions(start_date=start_date)
        
        # Calculate totals
        total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
        total_expenses = sum(t['amount'] for t in transactions if t['type'] == 'expense')
        balance = total_income - total_expenses
        
        # Update labels
        self.income_label.configure(text=f"${total_income:.2f}")
        self.expense_label.configure(text=f"${total_expenses:.2f}")
        self.balance_label.configure(text=f"${balance:.2f}")
        
        # Update color based on balance
        if balance >= 0:
            self.balance_label.configure(text_color="green")
        else:
            self.balance_label.configure(text_color="red")
    
    def run(self):
        """Start the application"""
        self.mainloop()

def main():
    app = SimpleFinanceApp()
    app.run()

if __name__ == "__main__":
    main()