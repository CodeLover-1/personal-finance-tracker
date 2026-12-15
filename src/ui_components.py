"""
UI Components Module
Contains reusable UI components and setup functions
"""

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from datetime import datetime

class UIComponents:
    """Class to manage reusable UI components"""
    
    @staticmethod
    def create_header(parent, title="Personal Finance Tracker"):
        """Create application header"""
        header_frame = ctk.CTkFrame(parent)
        header_frame.pack(fill='x', pady=(0, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text=title,
            font=("Arial", 24, "bold")
        )
        title_label.pack(pady=10)
        
        return header_frame
    
    @staticmethod
    def create_notebook(parent, tabs_info):
        """Create a notebook with specified tabs"""
        notebook = ttk.Notebook(parent)
        notebook.pack(fill='both', expand=True)
        
        tab_frames = {}
        for tab_name, tab_text in tabs_info.items():
            tab_frame = ttk.Frame(notebook)
            notebook.add(tab_frame, text=tab_text)
            tab_frames[tab_name] = tab_frame
        
        return notebook, tab_frames
    
    @staticmethod
    def create_treeview(parent, columns, height=15, **column_widths):
        """Create a treeview with specified columns"""
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=height)
        
        # Set column headings and widths
        for col in columns:
            tree.heading(col, text=col)
            width = column_widths.get(col, 100)
            tree.column(col, width=width)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True, padx=(10, 0))
        scrollbar.pack(side='right', fill='y', padx=(0, 10))
        
        return tree, scrollbar
    
    @staticmethod
    def create_label_with_entry(parent, label_text, entry_placeholder="", **entry_options):
        """Create a label with entry field"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill='x', pady=5)
        
        ctk.CTkLabel(frame, text=label_text).pack(side='left', padx=5)
        
        entry = ctk.CTkEntry(frame, placeholder_text=entry_placeholder, **entry_options)
        entry.pack(side='left', padx=5, fill='x', expand=True)
        
        return frame, entry
    
    @staticmethod
    def create_summary_cards(parent, card_info):
        """Create summary cards for dashboard"""
        cards_frame = ctk.CTkFrame(parent)
        cards_frame.pack(fill='x', pady=20)
        
        card_objects = {}
        for i, (card_id, card_title) in enumerate(card_info.items()):
            card = ctk.CTkFrame(cards_frame, width=200, height=100)
            card.grid(row=0, column=i, padx=10, pady=10)
            card.grid_propagate(False)
            
            ctk.CTkLabel(card, text=card_title, font=("Arial", 12, "bold")).pack(pady=5)
            label = ctk.CTkLabel(card, text="$0.00", font=("Arial", 16))
            label.pack(pady=5)
            
            card_objects[card_id] = {
                'frame': card,
                'label': label
            }
        
        return card_objects
    
    @staticmethod
    def create_date_entry(parent, placeholder="YYYY-MM-DD", default_today=True):
        """Create a date entry field with current date as default"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill='x', pady=5)
        
        ctk.CTkLabel(frame, text="Date:").pack(side='left', padx=5)
        date_entry = ctk.CTkEntry(frame, placeholder_text=placeholder)
        date_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        if default_today:
            date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        return frame, date_entry
    
    @staticmethod
    def create_amount_entry(parent, placeholder="0.00"):
        """Create an amount entry field"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill='x', pady=5)
        
        ctk.CTkLabel(frame, text="Amount:").pack(side='left', padx=5)
        amount_entry = ctk.CTkEntry(frame, placeholder_text=placeholder)
        amount_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        return frame, amount_entry
        
        return frame, amount_entry