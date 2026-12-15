# Personal Finance Tracker

A simplified, modular version of the Personal Finance Tracker application with better code organization for beginners.

## File Structure

- `main.py` - Main application class (under 500 lines)
- `ui_components.py` - Reusable UI components
- `transaction_manager.py` - Transaction-related operations
- `filter_manager.py` - Transaction filtering functionality
- `dialog_manager.py` - Dialog windows and user inputs

## Features

- Transaction management (add, update, delete)
- Category management
- Dashboard with summary cards and charts
- Budget tracking
- Recurring transactions
- Reports and CSV export

## How to Run

1. Make sure all required dependencies are installed
2. Run the main application:
   ```bash
   python src/main.py
   ```

## Code Structure Benefits

- **Modular**: Each functionality is separated into its own file
- **Beginner-friendly**: Simple functions with clear purposes
- **Reusable UI components**: Common UI elements are centralized
- **Easy to maintain**: Changes are localized to specific modules
- **Under 500 lines**: Main application file is concise and manageable