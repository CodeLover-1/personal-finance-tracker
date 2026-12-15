"""
Filter Manager Module
Handles all filtering operations for transactions
"""

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from ui_components import UIComponents

class FilterManager:
    """Class to manage transaction filtering"""
    
    def __init__(self, app, db, transaction_manager):
        self.app = app
        self.db = db
        self.transaction_manager = transaction_manager
    
    def setup_filters(self, parent):
        """Setup filter controls"""
        # Search field
        search_frame, self.search_entry = UIComponents.create_label_with_entry(
            parent, "Search:", "Search by description..."
        )
        
        # Date range filter
        self.date_from_entry = None
        self.date_to_entry = None
        date_frame = ctk.CTkFrame(parent)
        date_frame.pack(fill='x', pady=10, padx=20)
        
        ctk.CTkLabel(date_frame, text="Date Range:").pack(side='left', padx=5)
        self.date_from_entry = ctk.CTkEntry(date_frame, placeholder_text="From (YYYY-MM-DD)", width=120)
        self.date_from_entry.pack(side='left', padx=5)
        
        self.date_to_entry = ctk.CTkEntry(date_frame, placeholder_text="To (YYYY-MM-DD)", width=120)
        self.date_to_entry.pack(side='left', padx=5)
        
        # Type filter
        type_frame = ctk.CTkFrame(parent)
        type_frame.pack(fill='x', pady=5)
        
        ctk.CTkLabel(type_frame, text="Type:").pack(side='left', padx=5)
        self.filter_type_var = tk.StringVar(value="all")
        type_all_radio = ctk.CTkRadioButton(type_frame, text="All", variable=self.filter_type_var, value="all")
        type_all_radio.pack(side='left', padx=5)
        
        type_income_radio = ctk.CTkRadioButton(type_frame, text="Income", variable=self.filter_type_var, value="income")
        type_income_radio.pack(side='left', padx=5)
        
        type_expense_radio = ctk.CTkRadioButton(type_frame, text="Expense", variable=self.filter_type_var, value="expense")
        type_expense_radio.pack(side='left', padx=5)
        
        # Category filter
        category_frame = ctk.CTkFrame(parent)
        category_frame.pack(fill='x', pady=5)
        
        ctk.CTkLabel(category_frame, text="Category:").pack(side='left', padx=5)
        self.filter_category_var = tk.StringVar(value="all")
        self.filter_category_combo = ttk.Combobox(category_frame, state='readonly', width=150)
        self.filter_category_combo.pack(side='left', padx=5)
        self.filter_category_combo['values'] = ["All"]
        
        # Amount range filter
        amount_frame = ctk.CTkFrame(parent)
        amount_frame.pack(fill='x', pady=5)
        
        ctk.CTkLabel(amount_frame, text="Amount Range:").pack(side='left', padx=5)
        self.amount_from_entry = ctk.CTkEntry(amount_frame, placeholder_text="Min", width=80)
        self.amount_from_entry.pack(side='left', padx=5)
        
        ctk.CTkLabel(amount_frame, text="to").pack(side='left', padx=5)
        
        self.amount_to_entry = ctk.CTkEntry(amount_frame, placeholder_text="Max", width=80)
        self.amount_to_entry.pack(side='left', padx=5)
        
        # Buttons
        button_frame = ctk.CTkFrame(parent)
        button_frame.pack(pady=10)
        
        apply_filter_button = ctk.CTkButton(button_frame, text="Apply Filters", command=self.apply_filters)
        apply_filter_button.pack(side='left', padx=5)
        
        clear_filter_button = ctk.CTkButton(button_frame, text="Clear Filters", command=self.clear_filters)
        clear_filter_button.pack(side='left', padx=5)
    
    def apply_filters(self):
        """Apply search and filters to transactions"""
        search_term = self.search_entry.get().lower().strip()
        date_from = self.date_from_entry.get().strip()
        date_to = self.date_to_entry.get().strip()
        filter_type = self.filter_type_var.get()
        filter_category = self.filter_category_var.get()
        amount_from = self.amount_from_entry.get().strip()
        amount_to = self.amount_to_entry.get().strip()
        
        # Build filter parameters
        params = {}
        if date_from:
            params['start_date'] = date_from
        
        if date_to:
            params['end_date'] = date_to
        
        if filter_type != 'all':
            params['type'] = filter_type
        
        if filter_category != 'all':
            # Get category ID
            categories = self.db.get_categories()
            for category in categories:
                if category['name'] == filter_category:
                    params['category_id'] = category['id']
                    break
        
        # Get filtered transactions
        transactions = self.db.get_transactions(**params)
        
        # Apply search filter if needed
        if search_term:
            transactions = [t for t in transactions 
                          if search_term in t['description'].lower()]
        
        # Apply amount filter
        if amount_from:
            try:
                min_amount = float(amount_from)
                transactions = [t for t in transactions if t['amount'] >= min_amount]
            except ValueError:
                pass
        
        if amount_to:
            try:
                max_amount = float(amount_to)
                transactions = [t for t in transactions if t['amount'] <= max_amount]
            except ValueError:
                pass
        
        # Clear existing items
        for item in self.transaction_manager.transactions_tree.get_children():
            self.transaction_manager.transactions_tree.delete(item)
        
        # Add filtered transactions to tree
        for transaction in transactions:
            values = (
                transaction['id'],
                transaction['date'],
                transaction['description'],
                transaction['category_name'] or 'Uncategorized',
                f"${transaction['amount']:.2f}",
                transaction['type'].capitalize()
            )
            self.transaction_manager.transactions_tree.insert('', 'end', values=values)
    
    def clear_filters(self):
        """Clear all filters and refresh transactions"""
        # Clear filter inputs
        self.search_entry.delete(0, 'end')
        self.date_from_entry.delete(0, 'end')
        self.date_to_entry.delete(0, 'end')
        self.filter_type_var.set('all')
        self.filter_category_var.set('all')
        self.amount_from_entry.delete(0, 'end')
        self.amount_to_entry.delete(0, 'end')
        
        # Refresh transactions
        self.transaction_manager.refresh_transactions()