# Personal Finance Tracker 💰

A modern, user-friendly desktop application for managing personal finances. Built with Python and CustomTkinter, this application helps you track income, expenses, budgets, and provides insightful financial reports.

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.8+-yellow.svg)
![Status](https://img.shields.io/badge/Status-Stable-green.svg)

## Features

### Core Functionality
- **Transaction Management**: Add, edit, and delete transactions with ease
- **Income & Expense Tracking**: Categorize transactions for better financial insights
- **Monthly Dashboard**: Visual overview of your financial health
- **Budget Management**: Set and track monthly budgets by category
- **Recurring Transactions**: Automate regular payments and expenses

### Reports & Analytics
- **Financial Reports**: Generate monthly summaries with detailed breakdowns
- **Spending Trends**: Visualize your spending patterns over time
- **Category Analysis**: Understand where your money is going
- **Export to CSV**: Backup and share your financial data

### User Interface
- **Modern Design**: Clean, intuitive interface built with CustomTkinter
- **Responsive Layout**: Adapts to different screen sizes
- **Dark/Light Mode**: Choose your preferred theme
- **Search & Filters**: Find transactions quickly with advanced filtering

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/personal-finance-tracker.git
   cd personal-finance-tracker
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python src/main.py
   ```

### Dependencies

The application requires the following Python packages:

```
customtkinter>=5.0.0
matplotlib>=3.5.0
pandas>=1.3.0
```

## Platform Support

### Windows
1. Ensure Python 3.8+ is installed
2. Open Command Prompt or PowerShell
3. Follow the installation steps above

### Linux (Ubuntu/Debian)
```bash
# Install Python and pip if not already installed
sudo apt update
sudo apt install python3 python3-pip

# Install Python packages
pip3 install -r requirements.txt

# Run the application
python3 src/main.py
```

### macOS
```bash
# Install Python 3 if not already installed
brew install python

# Install Python packages
pip3 install -r requirements.txt

# Run the application
python3 src/main.py
```

## Project Structure

```
personal-finance-tracker/
├── src/
│   ├── main.py              # Main application entry point
│   ├── database.py          # Database operations and models
│   ├── charts.py            # Chart generation and visualization
│   ├── utils.py             # Utility functions (CSV, reports)
│   ├── ui_components.py     # Reusable UI components
│   ├── transaction_manager.py # Transaction handling logic
│   ├── filter_manager.py    # Filtering and search functionality
│   └── dialog_manager.py    # Dialog windows and user inputs
├── data/                   # Database files
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── PROJECT.md              # Project planning and features
```

## User Guide

### Adding Transactions

1. Navigate to the **Transactions** tab
2. Fill in the transaction details:
   - Amount (required)
   - Description (required)
   - Date (defaults to today)
   - Type (Income/Expense)
   - Category (select from dropdown)
3. Click **"Add Transaction"** to save

### Managing Categories

1. Go to the **Categories** tab
2. Click **"Add Category"**
3. Enter category name, select type, and choose a color
4. Save the new category

### Setting Budgets

1. Visit the **Budgets** tab
2. Click **"Add Budget"**
3. Select a category, enter amount, and set the month/year
4. Track your spending against the budget

### Viewing Reports

1. Go to the **Reports** tab
2. Click on report buttons:
   - **Monthly Report**: See income, expenses, and category breakdown
   - **Spending Trends**: View how your spending changes over time
   - **Export to CSV**: Download your transaction data

## Customization

### Adding New Categories

1. Open the application
2. Navigate to Categories tab
3. Click "Add Category" button
4. Fill in the details and save

### Changing Visual Theme

The application supports:
- Light mode (default)
- Dark mode
- Custom color schemes

Theme options can be configured in the code at the top of `main.py`.

### Exporting Data

1. Go to Reports tab
2. Click "Export to CSV" button
3. The file will be saved to your Downloads folder
4. CSV format includes all transaction details


## Development

### Running in Development Mode

1. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Enable debug mode:
   ```python
   # In main.py, set debug=True
   ctk.set_debug_mode(True)
   ```

### Code Structure

- **Modular Design**: Each component is separated for maintainability
- **Clean Architecture**: Business logic separated from UI code
- **Type Hints**: Used throughout for better code documentation
- **Error Handling**: Comprehensive error handling with user-friendly messages


### Development Guidelines

- Follow the existing code style
- Add type hints to new functions
- Include docstrings for public methods
- Test your changes thoroughly


## 🆘 Support

If you encounter any issues or have questions:

1. Check the [Issues](https://github.com/yourusername/personal-finance-tracker/issues) page
2. Search for existing issues before creating a new one
3. Create a new issue with:
   - Clear title
   - Detailed description
   - Steps to reproduce (if applicable)
   - Expected vs. actual behavior


##  Acknowledgments

- [CustomTkinter](https://github.com/T-vK/customtkinter) for the modern UI framework
- [Matplotlib](https://matplotlib.org/) for charting capabilities
- [Pandas](https://pandas.pydata.org/) for data manipulation
- SQLite for the lightweight database solution

---

Made with ❤️ by [Hassan Tahir]
