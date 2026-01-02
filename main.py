import tkinter as tk
from spendzen.database import DatabaseManager
from spendzen.logic import ExpenseManager
from spendzen.reports import ReportGenerator
from spendzen.gui import MainApp
import os

def main():
    # Ensure database is ready
    db = DatabaseManager()
    logic = ExpenseManager(db)
    reports = ReportGenerator(logic)
    
    root = tk.Tk()
    
    # Set theme if available (optional)
    try:
        style = tk.ttk.Style()
        style.theme_use('clam')
    except:
        pass
        
    app = MainApp(root, logic, reports)
    root.mainloop()

if __name__ == "__main__":
    main()
