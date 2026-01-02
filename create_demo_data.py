from spendzen.database import DatabaseManager
from spendzen.logic import ExpenseManager
import random
from datetime import datetime, timedelta

def create_demo_data():
    print("Generando datos de prueba...")
    db = DatabaseManager()
    logic = ExpenseManager(db)
    
    # Categories and Budgets
    categories = {
        "Alimentación": 3000,
        "Transporte": 1500,
        "Vivienda": 5000,
        "Entretenimiento": 1000,
        "Salud": 2000,
        "Otros": 500
    }
    
    print("Actualizando presupuestos...")
    for name, budget in categories.items():
        # Check if exists (it should from default init)
        # We update budget
        logic.update_budget(name, budget)

    # Expenses
    concepts = [
        ("Alimentación", ["Supermercado", "Restaurante", "Café", "Snacks"]),
        ("Transporte", ["Gasolina", "Uber", "Bus", "Mantenimiento"]),
        ("Entretenimiento", ["Cine", "Juegos", "Suscripción Netflix", "Salida"]),
        ("Salud", ["Farmacia", "Consulta", "Vitaminas"]),
        ("Otros", ["Regalo", "Reparación", "Varios"])
    ]
    
    print("Registrando gastos aleatorios...")
    # Generate for current month
    today = datetime.now()
    
    for _ in range(20):
        cat_name, cat_concepts = random.choice(concepts)
        concept = random.choice(cat_concepts)
        amount = round(random.uniform(10.0, 500.0), 2)
        
        # Random date in current month
        day = random.randint(1, 28)
        date_str = f"{today.year}-{today.month:02d}-{day:02d}"
        
        try:
            logic.add_expense(concept, amount, cat_name, date_str, "Demo data")
        except Exception as e:
            print(f"Error insertando: {e}")

    print("Datos de prueba generados exitosamente.")

if __name__ == "__main__":
    create_demo_data()
