from .database import DatabaseManager
from datetime import datetime

class ExpenseManager:
    def __init__(self, db_manager):
        self.db = db_manager

    def add_expense(self, concept, amount, category_name, date_str, notes=""):
        # Validate date
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Formato de fecha inválido. Use YYYY-MM-DD")

        # Get category ID
        category = self.db.fetch_one("SELECT id, budget FROM categories WHERE name = ?", (category_name,))
        if not category:
            raise ValueError(f"Categoría '{category_name}' no existe")
        
        category_id, budget = category

        # Check budget
        if budget > 0:
            current_month = date_str[:7] # YYYY-MM
            total_spent = self.get_total_spent_in_category(category_id, current_month)
            if total_spent + float(amount) > budget:
                pass # Alert will be handled by UI, logic just processes

        self.db.execute_query(
            "INSERT INTO expenses (concept, amount, category_id, date, notes) VALUES (?, ?, ?, ?, ?)",
            (concept, float(amount), category_id, date_str, notes)
        )
        return True, "Gasto registrado exitosamente"

    def get_expenses(self, start_date=None, end_date=None, category=None):
        query = '''
            SELECT e.id, e.concept, e.amount, c.name, e.date, e.notes 
            FROM expenses e 
            JOIN categories c ON e.category_id = c.id
            WHERE 1=1
        '''
        params = []
        if start_date:
            query += " AND e.date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND e.date <= ?"
            params.append(end_date)
        if category:
            query += " AND c.name = ?"
            params.append(category)
        
        query += " ORDER BY e.date DESC"
        return self.db.fetch_all(query, tuple(params))

    def get_categories(self):
        return self.db.fetch_all("SELECT name, budget FROM categories")

    def add_category(self, name, budget=0.0):
        try:
            self.db.execute_query("INSERT INTO categories (name, budget) VALUES (?, ?)", (name, float(budget)))
            return True, "Categoría creada"
        except Exception as e:
            return False, str(e)

    def update_budget(self, category_name, new_budget):
        self.db.execute_query("UPDATE categories SET budget = ? WHERE name = ?", (float(new_budget), category_name))

    def get_total_spent_in_category(self, category_id, month_str):
        # month_str format YYYY-MM
        query = "SELECT SUM(amount) FROM expenses WHERE category_id = ? AND strftime('%Y-%m', date) = ?"
        result = self.db.fetch_one(query, (category_id, month_str))
        return result[0] if result and result[0] else 0.0

    def get_stats_by_category(self, month_str=None):
        query = '''
            SELECT c.name, SUM(e.amount) 
            FROM expenses e 
            JOIN categories c ON e.category_id = c.id
        '''
        params = []
        if month_str:
            query += " WHERE strftime('%Y-%m', e.date) = ?"
            params.append(month_str)
        
        query += " GROUP BY c.name"
        return self.db.fetch_all(query, tuple(params))
