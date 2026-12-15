"""
Transaction Manager Module
Handles all transaction-related operations
"""

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from datetime import datetime
from ui_components import UIComponents

class TransactionManager:
    """Class to manage transaction operations"""
    
    def __init__(self, app, db):
        self.app = app
        self.db = db
        self.selected_transaction_id = None
    
    def setup_transaction_form(self, parent):
        """Setup transaction form UI"""
        # Amount
        amount_frame, self.amount_entry = UIComponents.create_amount_entry(parent)
        
        # Description
        desc_frame, self.description_entry = UIComponents.create_label_with_entry(
            parent, "Description:", "Transaction description"
        )
        
        # Date
        date_frame, self.date_entry = UIComponents.create_date_entry(parent)
        
        # Type
        type_frame = ctk.CTkFrame(parent)
        type_frame.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(type_frame, text="Type:").pack(side='left', padx=5)
        self.type_var = tk.StringVar(value="expense")
        
        ctk.CTkRadioButton(type_frame, text="Expense", variable=self.type_var, value="expense").pack(side='left', padx=5)
        ctk.CTkRadioButton(type_frame, text="Income", variable=self.type_var, value="income").pack(side='left', padx=5)
        
        # Category
        cat_frame, self.category_combo = UIComponents.create_label_with_entry(
            parent, "Category:", state='readonly'
        )
        
        # Buttons
        button_frame = ctk.CTkFrame(parent)
        button_frame.pack(pady=20, padx=20, fill='x')
        
        self.add_button = ctk.CTkButton(button_frame, text="Add Transaction", command=self.add_transaction)
        self.add_button.pack(side='left', padx=5, expand=True, fill='x')
        
        self.update_button = ctk.CTkButton(button_frame, text="Update Transaction", command=self.update_transaction)
        self.update_button.pack(side='left', padx=5, expand=True, fill='x')
        
        self.delete_button = ctk.CTkButton(button_frame, text="Delete Transaction", command=self.delete_transaction)
        self.delete_button.pack(side='left', padx=5, expand=True, fill='x')
        
        # Status label
        self.status_label = ctk.CTkLabel(parent, text="", text_color="green")
        self.status_label.pack(pady=10)
    
    def setup_transactions_list(self, parent):
        """Setup transactions list UI"""
        columns = ('ID', 'Date', 'Description', 'Category', 'Amount', 'Type')
        self.transactions_tree, _ = UIComponents.create_treeview(
            parent, columns, height=20, 
            ID=50, Date=80, Description=150, Category=100, Amount=80, Type=70
        )
        
        # Bind selection event
        self.transactions_tree.bind('<<TreeviewSelect>>', self.on_transaction_select)
    
    def on_transaction_select(self, event):
        """Handle transaction selection"""
        selection = self.transactions_tree.selection()
        if selection:
            # Get selected item data
            item = self.transactions_tree.item(selection[0])
            values = item['values']
            
            # Fill form fields
            self.selected_transaction_id = values[0]
            
            # Get transaction details from database
            transactions = self.db.get_transactions()
            for transaction in transactions:
                if transaction['id'] == self.selected_transaction_id:
                    self.amount_entry.delete(0, 'end')
                    self.amount_entry.insert(0, str(transaction['amount']))
                    
                    self.description_entry.delete(0, 'end')
                    self.description_entry.insert(0, transaction['description'])
                    
                    self.date_entry.delete(0, 'end')
                    self.date_entry.insert(0, transaction['date'])
                    
                    self.type_var.set(transaction['type'])
                    
                    # Update categories for selected type
                    self.app.refresh_categories()
                    if transaction.get('category_name'):
                        self.category_var.set(transaction['category_name'])
                    else:
                        self.category_var.set('')
                    
                    break
    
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
            self.app.refresh_transactions()
            self.app.refresh_dashboard()
            
            self.status_label.configure(text="Transaction added successfully!")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"Error adding transaction: {str(e)}")
    
    def update_transaction(self):
        """Update selected transaction"""
        if not hasattr(self, 'selected_transaction_id'):
            messagebox.showerror("Error", "Please select a transaction to update")
            return
        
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
            
            # Update transaction
            success = self.db.update_transaction(
                self.selected_transaction_id,
                amount,
                description,
                category_id,
                date,
                transaction_type
            )
            
            if success:
                # Refresh lists
                self.app.refresh_transactions()
                self.app.refresh_dashboard()
                
                self.status_label.configure(text="Transaction updated successfully!")
                
                # Clear selection
                self.selected_transaction_id = None
            else:
                messagebox.showerror("Error", "Failed to update transaction")
                
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"Error updating transaction: {str(e)}")
    
    def delete_transaction(self):
        """Delete selected transaction"""
        if not hasattr(self, 'selected_transaction_id'):
            messagebox.showerror("Error", "Please select a transaction to delete")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this transaction?"):
            success = self.db.delete_transaction(self.selected_transaction_id)
            
            if success:
                # Refresh lists
                self.app.refresh_transactions()
                self.app.refresh_dashboard()
                
                self.status_label.configure(text="Transaction deleted successfully!", text_color="green")
                
                # Clear form
                self.amount_entry.delete(0, 'end')
                self.description_entry.delete(0, 'end')
                self.date_entry.delete(0, 'end')
                self.date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
                
                # Clear selection
                self.selected_transaction_id = None
            else:
                messagebox.showerror("Error", "Failed to delete transaction")
    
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
                transaction['category_name'] or 'Uncategorized',
                f"${transaction['amount']:.2f}",
                transaction['type'].capitalize()
            )
            self.transactions_tree.insert('', 'end', values=values)