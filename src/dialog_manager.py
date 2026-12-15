"""
Dialog Manager Module
Handles all dialog windows and user inputs
"""

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from datetime import datetime
from ui_components import UIComponents

class DialogManager:
    """Class to manage dialog windows"""
    
    def __init__(self, app, db):
        self.app = app
        self.db = db
    
    def add_category_dialog(self):
        """Show dialog to add new category"""
        dialog = tk.Toplevel(self.app)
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
        
        ctk.CTkLabel(dialog, text="Color:").pack(pady=(20, 5))
        color_entry = ctk.CTkEntry(dialog, placeholder_text="#RRGGBB (e.g., #ff6b6b)")
        color_entry.pack(pady=5, padx=20, fill='x')
        color_entry.insert(0, "#007acc")
        
        def save_category():
            name = name_entry.get().strip()
            type = type_var.get()
            color = color_entry.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Please enter a category name")
                return
            
            if not color:
                color = "#007acc"
            
            # Add category to database
            category_id = self.db.add_category(name, type, color)
            
            if category_id:
                messagebox.showinfo("Success", "Category added successfully!")
                self.app.refresh_categories()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Category already exists!")
        
        # Save button
        save_button = ctk.CTkButton(dialog, text="Save Category", command=save_category)
        save_button.pack(pady=20)
    
    def add_recurring_dialog(self):
        """Show dialog to add new recurring transaction"""
        dialog = tk.Toplevel(self.app)
        dialog.title("Add Recurring Transaction")
        dialog.geometry("500x500")
        
        # Form fields
        ctk.CTkLabel(dialog, text="Description:").pack(pady=(20, 5))
        recurring_desc_entry = ctk.CTkEntry(dialog, placeholder_text="Enter description")
        recurring_desc_entry.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(dialog, text="Amount:").pack(pady=(20, 5))
        recurring_amount_entry = ctk.CTkEntry(dialog, placeholder_text="Enter amount")
        recurring_amount_entry.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(dialog, text="Category:").pack(pady=(20, 5))
        categories = self.db.get_categories(type='expense')
        category_names = [c['name'] for c in categories]
        recurring_category_var = tk.StringVar()
        recurring_category_combo = ctk.CTkComboBox(dialog, variable=recurring_category_var, 
                                                  values=category_names, state='readonly')
        recurring_category_combo.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(dialog, text="Frequency:").pack(pady=(20, 5))
        frequencies = ['Weekly', 'Biweekly', 'Monthly', 'Yearly']
        recurring_freq_var = tk.StringVar(value='Monthly')
        freq_combo = ctk.CTkComboBox(dialog, variable=recurring_freq_var, values=frequencies, state='readonly')
        freq_combo.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(dialog, text="Start Date:").pack(pady=(20, 5))
        recurring_start_entry = ctk.CTkEntry(dialog, placeholder_text="YYYY-MM-DD")
        recurring_start_entry.pack(pady=5, padx=20, fill='x')
        recurring_start_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        ctk.CTkLabel(dialog, text="End Date (Optional):").pack(pady=(20, 5))
        recurring_end_entry = ctk.CTkEntry(dialog, placeholder_text="YYYY-MM-DD")
        recurring_end_entry.pack(pady=5, padx=20, fill='x')
        
        def save_recurring():
            description = recurring_desc_entry.get().strip()
            amount = float(recurring_amount_entry.get())
            category_name = recurring_category_var.get()
            frequency = recurring_freq_var.get().lower()
            start_date = recurring_start_entry.get().strip()
            end_date = recurring_end_entry.get().strip() or None
            
            if not description:
                messagebox.showerror("Error", "Please enter a description")
                return
            
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            
            if not start_date:
                messagebox.showerror("Error", "Please enter a start date")
                return
            
            # Get category ID
            category_id = None
            for category in categories:
                if category['name'] == category_name:
                    category_id = category['id']
                    break
            
            # Add recurring transaction
            recurring_id = self.app.recurring_expenses.add_recurring_transaction(
                amount, description, category_id, frequency, start_date, end_date
            )
            
            if recurring_id:
                messagebox.showinfo("Success", "Recurring transaction added successfully!")
                self.app.refresh_recurring()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to add recurring transaction!")
        
        # Save button
        save_button = ctk.CTkButton(dialog, text="Save Recurring Transaction", command=save_recurring)
        save_button.pack(pady=20)
    
    def add_budget_dialog(self):
        """Show dialog to add new budget"""
        dialog = tk.Toplevel(self.app)
        dialog.title("Add Budget")
        dialog.geometry("400x400")
        
        # Form fields
        ctk.CTkLabel(dialog, text="Category:").pack(pady=(20, 5))
        categories = self.db.get_categories()
        category_names = [c['name'] for c in categories]
        category_var = tk.StringVar()
        category_combo = ctk.CTkComboBox(dialog, variable=category_var, values=category_names, state='readonly')
        category_combo.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(dialog, text="Amount:").pack(pady=(20, 5))
        amount_entry = ctk.CTkEntry(dialog, placeholder_text="Enter budget amount")
        amount_entry.pack(pady=5, padx=20, fill='x')
        
        ctk.CTkLabel(dialog, text="Month:").pack(pady=(20, 5))
        month_var = tk.StringVar()
        months = ['January', 'February', 'March', 'April', 'May', 'June',
                 'July', 'August', 'September', 'October', 'November', 'December']
        month_combo = ctk.CTkComboBox(dialog, variable=month_var, values=months, state='readonly')
        month_combo.pack(pady=5, padx=20, fill='x')
        month_combo.set(datetime.now().strftime('%B'))
        
        ctk.CTkLabel(dialog, text="Year:").pack(pady=(20, 5))
        year_var = tk.StringVar()
        year_entry = ctk.CTkEntry(dialog, placeholder_text="Enter year")
        year_entry.pack(pady=5, padx=20, fill='x')
        year_entry.insert(0, datetime.now().strftime('%Y'))
        
        def save_budget():
            category_name = category_var.get()
            amount = float(amount_entry.get())
            month = month_var.get()
            year = int(year_entry.get())
            
            if not category_name:
                messagebox.showerror("Error", "Please select a category")
                return
            
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            
            # Get category ID
            category_id = None
            for category in categories:
                if category['name'] == category_name:
                    category_id = category['id']
                    break
            
            # Add budget to database
            budget_id = self.db.add_budget(category_id, amount, month, year)
            
            if budget_id:
                messagebox.showinfo("Success", "Budget added successfully!")
                self.app.refresh_budgets()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Budget already exists for this category/month/year!")
        
        # Save button
        save_button = ctk.CTkButton(dialog, text="Save Budget", command=save_budget)
        save_button.pack(pady=20)