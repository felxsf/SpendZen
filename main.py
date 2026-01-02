import ttkbootstrap as ttk
from ttkbootstrap.constants import *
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
    
    # Use ttkbootstrap Window
    root = ttk.Window(themename="flatly")
    
    app = MainApp(root, logic, reports)
    root.mainloop()

if __name__ == "__main__":
    main()
