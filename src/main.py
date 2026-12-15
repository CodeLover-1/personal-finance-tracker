"""
Polished Personal Finance Tracker
Improved UI while keeping the code simple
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

class FinanceTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Application settings
        self.title("Personal Finance Tracker")
        self.geometry("1200x800")
        
        # Set theme
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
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
        self.refresh_categories()
    
    def setup_ui(self):
        """Setup the main user interface"""
        # Configure grid layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create main container with padding
        main_container = ctk.CTkFrame(self, corner_radius=10)
        main_container.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        
        # Create header with better styling
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        # Title with icon and better styling
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(fill="x", pady=10)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="💰 Personal Finance Tracker",
            font=("Arial", 28, "bold"),
            text_color="#2c3e50"
        )
        title_label.pack()
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Track your income, expenses, and achieve your financial goals",
            font=("Arial", 14),
            text_color="#7f8c8d"
        )
        subtitle_label.pack(pady=(5, 0))
        
        # Create notebook with tabs
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill="both", expand=True)
        
        # Configure tab styling
        style = ttk.Style()
        style.configure("TNotebook", tabposition="n")
        style.configure("TNotebook.Tab", padding=[20, 10])
        
        # Create tabs
        self.transactions_tab = ttk.Frame(self.notebook)
        self.categories_tab = ttk.Frame(self.notebook)
        self.dashboard_tab = ttk.Frame(self.notebook)
        self.reports_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.transactions_tab, text="💳 Transactions")
        self.notebook.add(self.categories_tab, text="📂 Categories")
        self.notebook.add(self.dashboard_tab, text="📊 Dashboard")
        self.notebook.add(self.reports_tab, text="📈 Reports")
        
        # Setup tabs
        self.setup_transactions_tab()
        self.setup_categories_tab()
        self.setup_dashboard_tab()
        self.setup_reports_tab()
    
    def setup_transactions_tab(self):
        """Setup the transactions management tab with better styling"""
        # Create main container
        main_container = ctk.CTkFrame(self.transactions_tab, corner_radius=10)
        main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Use grid layout for better organization
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=2)
        main_container.grid_rowconfigure(0, weight=1)
        
        # Left panel - Form
        left_panel = ctk.CTkFrame(main_container, fg_color="#ecf0f1", corner_radius=10)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_panel.grid_propagate(False)
        
        # Form header
        form_header = ctk.CTkFrame(left_panel, fg_color="transparent")
        form_header.pack(fill="x", pady=(15, 10))
        ctk.CTkLabel(
            form_header,
            text="Add New Transaction",
            font=("Arial", 18, "bold"),
            text_color="#2c3e50"
        ).pack()
        
        # Create form widgets first
        self.amount_entry = ctk.CTkEntry(left_panel, placeholder_text="0.00", height=40)
        self.description_entry = ctk.CTkEntry(left_panel, placeholder_text="Enter description", height=40)
        self.date_entry = ctk.CTkEntry(left_panel, placeholder_text="YYYY-MM-DD", height=40)
        self.category_combo = ctk.CTkComboBox(left_panel, state='readonly', height=40)
        
        # Form sections with better spacing
        sections = [
            ("💵 Amount", self.amount_entry),
            ("📝 Description", self.description_entry),
            ("📅 Date", self.date_entry),
            ("💳 Type", self.setup_type_selector()),
            ("📂 Category", self.category_combo)
        ]
        
        for label_text, widget in sections:
            section_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
            section_frame.pack(fill="x", padx=15, pady=5)
            
            ctk.CTkLabel(
                section_frame,
                text=label_text,
                font=("Arial", 12, "bold"),
                text_color="#34495e"
            ).pack(anchor="w", pady=(0, 5))
            
            widget.pack(fill="x", pady=(0, 10))
        
        # Set default date
        self.date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Action buttons with icons
        button_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        button_frame.pack(fill="x", padx=15, pady=15)
        
        self.add_button = ctk.CTkButton(
            button_frame,
            text="➕ Add Transaction",
            command=self.add_transaction,
            height=45,
            font=("Arial", 12, "bold"),
            fg_color="#27ae60"
        )
        self.add_button.pack(fill="x", pady=5)
        
        # Status label
        self.status_label = ctk.CTkLabel(
            left_panel,
            text="",
            text_color="#27ae60",
            font=("Arial", 11)
        )
        self.status_label.pack(pady=10)
        
        # Right panel - Transaction list
        right_panel = ctk.CTkFrame(main_container, fg_color="#ecf0f1", corner_radius=10)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_panel.grid_propagate(False)
        
        # List header
        list_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        list_header.pack(fill="x", pady=(15, 10))
        ctk.CTkLabel(
            list_header,
            text="Recent Transactions",
            font=("Arial", 18, "bold"),
            text_color="#2c3e50"
        ).pack()
        
        # Transactions list
        list_container = ctk.CTkFrame(right_panel, fg_color="transparent")
        list_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Create treeview with better styling
        columns = ('ID', 'Date', 'Description', 'Category', 'Amount', 'Type')
        self.transactions_tree = ttk.Treeview(
            list_container,
            columns=columns,
            show='headings',
            height=20,
            style="Treeview"
        )
        
        # Configure column widths
        column_widths = {'ID': 50, 'Date': 100, 'Description': 200, 'Category': 150, 'Amount': 100, 'Type': 80}
        for col, width in column_widths.items():
            self.transactions_tree.heading(col, text=col)
            self.transactions_tree.column(col, width=width, anchor='center')
        
        # Style the treeview
        style = ttk.Style()
        style.configure("Treeview", background="#ffffff", foreground="#2c3e50", fieldbackground="#ffffff", rowheight=25)
        style.configure("Treeview.Heading", background="#34495e", foreground="#ffffff", font=("Arial", 10, "bold"))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.transactions_tree.yview)
        self.transactions_tree.configure(yscrollcommand=scrollbar.set)
        
        self.transactions_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def setup_type_selector(self):
        """Setup type selector with radio buttons"""
        type_frame = ctk.CTkFrame(self.transactions_tab, fg_color="transparent")
        type_frame.pack(fill="x", padx=15, pady=5)
        
        self.type_var = tk.StringVar(value="expense")
        
        expense_radio = ctk.CTkRadioButton(
            type_frame,
            text="🔴 Expense",
            variable=self.type_var,
            value="expense",
            text_color="#e74c3c"
        )
        expense_radio.pack(side="left", padx=(0, 20))
        
        income_radio = ctk.CTkRadioButton(
            type_frame,
            text="💰 Income",
            variable=self.type_var,
            value="income",
            text_color="#27ae60"
        )
        income_radio.pack(side="left")
        
        return type_frame
    
    def setup_categories_tab(self):
        """Setup the categories management tab with better styling"""
        # Main container
        main_container = ctk.CTkFrame(self.categories_tab, corner_radius=10)
        main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header
        header = ctk.CTkFrame(main_container, fg_color="transparent")
        header.pack(fill="x", pady=(15, 20))
        
        ctk.CTkLabel(
            header,
            text="📂 Categories",
            font=("Arial", 24, "bold"),
            text_color="#2c3e50"
        ).pack()
        
        # Categories list container
        list_container = ctk.CTkFrame(main_container, fg_color="#ecf0f1", corner_radius=10)
        list_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Categories list
        columns = ('Name', 'Type', 'Color')
        self.categories_tree = ttk.Treeview(
            list_container,
            columns=columns,
            show='headings',
            height=20
        )
        
        # Configure columns
        column_widths = {'Name': 200, 'Type': 150, 'Color': 100}
        for col, width in column_widths.items():
            self.categories_tree.heading(col, text=col)
            self.categories_tree.column(col, width=width, anchor='center')
        
        # Style the treeview
        style = ttk.Style()
        style.configure("Categories.Treeview", background="#ffffff", foreground="#2c3e50", fieldbackground="#ffffff", rowheight=30)
        style.configure("Categories.Treeview.Heading", background="#34495e", foreground="#ffffff", font=("Arial", 10, "bold"))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.categories_tree.yview)
        self.categories_tree.configure(yscrollcommand=scrollbar.set)
        
        self.categories_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Add category button
        button_container = ctk.CTkFrame(main_container, fg_color="transparent")
        button_container.pack(fill="x", padx=15, pady=(0, 15))
        
        add_button = ctk.CTkButton(
            button_container,
            text="➕ Add New Category",
            command=self.add_category_dialog,
            height=45,
            font=("Arial", 12, "bold"),
            fg_color="#3498db"
        )
        add_button.pack()
        
        # Initialize categories
        self.refresh_categories()
    
    def setup_dashboard_tab(self):
        """Setup the dashboard tab with better styling"""
        # Main container
        main_container = ctk.CTkFrame(self.dashboard_tab, corner_radius=10)
        main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header
        header = ctk.CTkFrame(main_container, fg_color="transparent")
        header.pack(fill="x", pady=(15, 20))
        
        ctk.CTkLabel(
            header,
            text="📊 Financial Overview",
            font=("Arial", 24, "bold"),
            text_color="#2c3e50"
        ).pack()
        
        # Summary cards container
        cards_container = ctk.CTkFrame(main_container, fg_color="transparent")
        cards_container.pack(fill="x", pady=(0, 30))
        
        # Create summary cards in a row
        # Create labels first
        self.income_label = ctk.CTkLabel(cards_container, text="$0.00", font=("Arial", 20, "bold"))
        self.expense_label = ctk.CTkLabel(cards_container, text="$0.00", font=("Arial", 20, "bold"))
        self.balance_label = ctk.CTkLabel(cards_container, text="$0.00", font=("Arial", 20, "bold"))
        
        cards_info = [
            ("💰", "Total Income", "#27ae60", self.income_label),
            ("💸", "Total Expenses", "#e74c3c", self.expense_label),
            ("⚖️", "Net Balance", "#3498db", self.balance_label)
        ]
        
        for icon, title, color, label in cards_info:
            card = ctk.CTkFrame(cards_container, fg_color=color, corner_radius=15)
            card.pack(side="left", fill="x", expand=True, padx=(0, 10 if icon != "⚖️" else 0))
            card.pack_propagate(False)
            card.configure(height=120)
            
            card_content = ctk.CTkFrame(card, fg_color="transparent")
            card_content.pack(fill="both", expand=True, padx=15, pady=15)
            
            ctk.CTkLabel(
                card_content,
                text=icon + " " + title,
                font=("Arial", 12, "bold"),
                text_color="white"
            ).pack()
            
            label.pack()
            label.configure(text_color="white")
        
        # Recent transactions section
        transactions_header = ctk.CTkFrame(main_container, fg_color="transparent")
        transactions_header.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            transactions_header,
            text="📝 Recent Transactions",
            font=("Arial", 18, "bold"),
            text_color="#2c3e50"
        ).pack()
        
        # Transactions list container
        list_container = ctk.CTkFrame(main_container, fg_color="#ecf0f1", corner_radius=10)
        list_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Create a smaller treeview for recent transactions
        columns = ('Date', 'Description', 'Amount', 'Type')
        self.dashboard_transactions_tree = ttk.Treeview(
            list_container,
            columns=columns,
            show='headings',
            height=10
        )
        
        # Configure columns
        column_widths = {'Date': 100, 'Description': 250, 'Amount': 100, 'Type': 80}
        for col, width in column_widths.items():
            self.dashboard_transactions_tree.heading(col, text=col)
            self.dashboard_transactions_tree.column(col, width=width, anchor='center')
        
        # Style the treeview
        style = ttk.Style()
        style.configure("Dashboard.Treeview", background="#ffffff", foreground="#2c3e50", fieldbackground="#ffffff", rowheight=25)
        style.configure("Dashboard.Treeview.Heading", background="#34495e", foreground="#ffffff", font=("Arial", 10, "bold"))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.dashboard_transactions_tree.yview)
        self.dashboard_transactions_tree.configure(yscrollcommand=scrollbar.set)
        
        self.dashboard_transactions_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Refresh dashboard
        self.refresh_dashboard()
    
    def setup_reports_tab(self):
        """Setup the reports tab with better styling"""
        # Main container
        main_container = ctk.CTkFrame(self.reports_tab, corner_radius=10)
        main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header
        header = ctk.CTkFrame(main_container, fg_color="transparent")
        header.pack(fill="x", pady=(15, 20))
        
        ctk.CTkLabel(
            header,
            text="📈 Financial Reports",
            font=("Arial", 24, "bold"),
            text_color="#2c3e50"
        ).pack()
        
        # Action buttons container
        buttons_container = ctk.CTkFrame(main_container, fg_color="transparent")
        buttons_container.pack(fill="x", pady=(0, 20))
        
        buttons = [
            ("📊 Monthly Report", self.generate_monthly_report, "#3498db"),
            ("📈 Spending Trends", self.show_spending_trends, "#9b59b6"),
            ("💾 Export to CSV", self.export_csv, "#27ae60")
        ]
        
        for text, command, color in buttons:
            button = ctk.CTkButton(
                buttons_container,
                text=text,
                command=command,
                height=40,
                font=("Arial", 11, "bold"),
                fg_color=color
            )
            button.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        # Reports display area
        self.reports_text = ctk.CTkTextbox(
            main_container,
            wrap='word',
            height=300,
            font=("Arial", 11),
            fg_color="#ecf0f1",
            border_width=0,
            corner_radius=10
        )
        self.reports_text.pack(fill="both", expand=True, padx=15, pady=(0, 15))
    
    def add_transaction(self):
        """Add a new transaction with better error handling"""
        try:
            # Get form values
            amount = float(self.amount_entry.get())
            description = self.description_entry.get().strip()
            date = self.date_entry.get().strip()
            transaction_type = self.type_var.get()
            category_name = self.category_var.get()
            
            # Validate
            if not description:
                self.show_error("Please enter a description")
                return
            
            if amount <= 0:
                self.show_error("Amount must be positive")
                return
            
            if not date:
                self.show_error("Please enter a date")
                return
            
            # Get category ID
            categories = self.db.get_categories(type=transaction_type)
            category_id = None
            for category in categories:
                if category['name'] == category_name:
                    category_id = category['id']
                    break
            
            if category_id is None:
                self.show_error("Please select a valid category")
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
            
            self.show_success("Transaction added successfully!")
            
        except ValueError:
            self.show_error("Please enter a valid amount")
        except Exception as e:
            self.show_error(f"Error adding transaction: {str(e)}")
    
    def add_category_dialog(self):
        """Show dialog to add new category with better styling"""
        dialog = tk.Toplevel(self)
        dialog.title("Add New Category")
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.transient(self)
        dialog.grab_set()
        
        # Main container
        main_container = ctk.CTkFrame(dialog, corner_radius=10)
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            main_container,
            text="➕ Create New Category",
            font=("Arial", 20, "bold"),
            text_color="#2c3e50"
        )
        title_label.pack(pady=(20, 30))
        
        # Create form widgets first
        self.name_entry = ctk.CTkEntry(main_container, placeholder_text="Enter category name", height=40)
        self.color_entry = ctk.CTkEntry(main_container, placeholder_text="#RRGGBB (e.g., #3498db)", height=40)
        
        # Form fields
        fields = [
            ("Category Name:", self.name_entry),
            ("Type:", self.setup_dialog_type_selector()),
            ("Color:", self.color_entry)
        ]
        
        for label_text, widget in fields:
            field_frame = ctk.CTkFrame(main_container, fg_color="transparent")
            field_frame.pack(fill="x", padx=30, pady=10)
            
            ctk.CTkLabel(
                field_frame,
                text=label_text,
                font=("Arial", 12, "bold"),
                text_color="#34495e"
            ).pack(anchor="w", pady=(0, 5))
            
            widget.pack(fill="x")
        
        # Set default color
        self.color_entry.insert(0, "#3498db")
        
        # Buttons
        button_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        button_frame.pack(fill="x", padx=30, pady=(20, 20))
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            width=120,
            height=40,
            fg_color="#95a5a6"
        )
        cancel_button.pack(side="left", padx=(0, 10))
        
        save_button = ctk.CTkButton(
            button_frame,
            text="💾 Save Category",
            command=lambda: self.save_category(dialog),
            width=150,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="#27ae60"
        )
        save_button.pack(side="left")
        
        # Focus on name entry
        self.name_entry.focus_set()
    
    def setup_dialog_type_selector(self):
        """Setup type selector in dialog"""
        type_frame = ctk.CTkFrame(self.reports_tab, fg_color="transparent")
        type_frame.pack(fill="x", padx=30, pady=10)
        
        self.type_var = tk.StringVar(value="expense")
        
        expense_radio = ctk.CTkRadioButton(
            type_frame,
            text="🔴 Expense",
            variable=self.type_var,
            value="expense",
            text_color="#e74c3c"
        )
        expense_radio.pack(side="left", padx=(0, 20))
        
        income_radio = ctk.CTkRadioButton(
            type_frame,
            text="💰 Income",
            variable=self.type_var,
            value="income",
            text_color="#27ae60"
        )
        income_radio.pack(side="left")
        
        return type_frame
    
    def save_category(self, dialog):
        """Save category from dialog"""
        try:
            name = self.name_entry.get().strip()
            type = self.type_var.get()
            color = self.color_entry.get().strip()
            
            if not name:
                self.show_error("Please enter a category name")
                return
            
            if not color:
                color = "#3498db"
            
            # Add category to database
            category_id = self.db.add_category(name, type, color)
            
            if category_id:
                self.show_success("Category added successfully!")
                self.refresh_categories()
                dialog.destroy()
            else:
                self.show_error("Category already exists!")
                
        except Exception as e:
            self.show_error(f"Error adding category: {str(e)}")
    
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
            # Add icon to type display
            type_icon = "💰" if category['type'] == 'income' else "💸"
            self.categories_tree.insert('', 'end', values=(
                category['name'],
                type_icon + " " + category['type'].capitalize(),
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
        self.income_label.configure(text=f"${total_income:,.2f}")
        self.expense_label.configure(text=f"${total_expenses:,.2f}")
        self.balance_label.configure(text=f"${balance:,.2f}")
        
        # Update color based on balance
        if balance >= 0:
            self.balance_label.configure(text_color="#27ae60")
        else:
            self.balance_label.configure(text_color="#e74c3c")
        
        # Update recent transactions in dashboard
        for item in self.dashboard_transactions_tree.get_children():
            self.dashboard_transactions_tree.delete(item)
        
        # Show only recent transactions
        recent_transactions = transactions[:10]
        for transaction in recent_transactions:
            type_icon = "💰" if transaction['type'] == 'income' else "💸"
            values = (
                transaction['date'],
                transaction['description'],
                f"${transaction['amount']:.2f}",
                type_icon + " " + transaction['type'].capitalize()
            )
            self.dashboard_transactions_tree.insert('', 'end', values=values)
    
    def export_csv(self):
        """Export transactions to CSV"""
        try:
            success = self.csv_manager.export_transactions_to_csv()
            if success:
                self.show_success("Transactions exported successfully!")
            else:
                self.show_error("Failed to export transactions.")
        except Exception as e:
            self.show_error(f"Error exporting: {str(e)}")
    
    def generate_monthly_report(self):
        """Generate and display monthly report"""
        try:
            current_date = datetime.now()
            report = self.financial_reports.generate_monthly_report(
                year=current_date.year, 
                month=current_date.strftime('%B')
            )
            
            # Format report
            report_text = f"📊 Monthly Report - {report['month']} {report['year']}\n"
            report_text += "=" * 50 + "\n\n"
            
            # Summary with icons
            report_text += f"💰 Total Income: ${report['total_income']:,.2f}\n"
            report_text += f"💸 Total Expenses: ${report['total_expenses']:,.2f}\n"
            report_text += f"⚖️ Net Balance: ${report['net_balance']:,.2f}\n\n"
            report_text += f"📝 Transactions: {report['transaction_count']}\n\n"
            
            # Category breakdown
            report_text += "📂 Category Breakdown:\n"
            report_text += "-" * 50 + "\n"
            
            for category, totals in report['category_totals'].items():
                if totals['income'] > 0:
                    report_text += f"📈 {category} (Income): ${totals['income']:,.2f}\n"
                if totals['expenses'] > 0:
                    report_text += f"📉 {category} (Expenses): ${totals['expenses']:,.2f}\n"
            
            self.reports_text.delete('1.0', 'end')
            self.reports_text.insert('1.0', report_text)
            
        except Exception as e:
            self.show_error(f"Error generating report: {str(e)}")
    
    def show_spending_trends(self):
        """Show spending trends"""
        try:
            trends = self.financial_reports.generate_spending_trends(months=6)
            
            # Format trends
            trends_text = f"📈 Spending Trends (Last {trends['period_months']} months)\n"
            trends_text += "=" * 60 + "\n\n"
            
            # Show monthly expenses
            trends_text += "💸 Monthly Expenses:\n"
            trends_text += "-" * 40 + "\n"
            for month in trends['monthly_expenses']:
                trends_text += f"📅 {month['month']}: ${month['total_expenses']:,.2f}\n"
            
            self.reports_text.delete('1.0', 'end')
            self.reports_text.insert('1.0', trends_text)
            
        except Exception as e:
            self.show_error(f"Error generating trends: {str(e)}")
    
    def show_success(self, message):
        """Show success message"""
        self.status_label.configure(text="✓ " + message, text_color="#27ae60")
    
    def show_error(self, message):
        """Show error message"""
        self.status_label.configure(text="✗ " + message, text_color="#e74c3c")
    
    def run(self):
        """Start the application"""
        self.mainloop()

def main():
    app = FinanceTrackerApp()
    app.run()

if __name__ == "__main__":
    main()