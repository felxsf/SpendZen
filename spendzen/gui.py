import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, filedialog
from ttkbootstrap.widgets import DateEntry
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class MainApp:
    def __init__(self, root, logic_manager, report_manager):
        self.root = root
        self.logic = logic_manager
        self.reports = report_manager
        self.root.title("SpendZen - Gestor de Gastos Personales")
        self.root.geometry("1100x750")
        
        self.create_widgets()

    def create_widgets(self):
        # Notebook for tabs
        self.notebook = ttk.Notebook(self.root, bootstyle="primary")
        self.notebook.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Tabs
        self.tab_register = ttk.Frame(self.notebook, padding=10)
        self.tab_view = ttk.Frame(self.notebook, padding=10)
        self.tab_analysis = ttk.Frame(self.notebook, padding=10)
        self.tab_settings = ttk.Frame(self.notebook, padding=10)
        
        self.notebook.add(self.tab_register, text="Registrar Gasto")
        self.notebook.add(self.tab_view, text="Movimientos")
        self.notebook.add(self.tab_analysis, text="Análisis")
        self.notebook.add(self.tab_settings, text="Configuración")
        
        self.setup_register_tab()
        self.setup_view_tab()
        self.setup_analysis_tab()
        self.setup_settings_tab()
        
        # Bind tab change to refresh
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

    def on_tab_change(self, event):
        tab = event.widget.tab('current')['text']
        if tab == "Movimientos":
            self.refresh_view_tab()
        elif tab == "Análisis":
            self.refresh_analysis_tab()
        elif tab == "Configuración":
            self.refresh_settings_list()
        elif tab == "Registrar Gasto":
            self.refresh_category_combobox()

    # --- Register Tab ---
    def setup_register_tab(self):
        # Center the form
        container = ttk.Frame(self.tab_register)
        container.pack(expand=True, fill='both')
        
        frame = ttk.Labelframe(container, text="Nuevo Gasto", padding=30, bootstyle="info")
        frame.place(relx=0.5, rely=0.4, anchor='center')
        
        # Grid layout for better alignment
        ttk.Label(frame, text="Concepto:", font=("Helvetica", 10)).grid(row=0, column=0, sticky='w', pady=10, padx=5)
        self.entry_concept = ttk.Entry(frame, width=40)
        self.entry_concept.grid(row=0, column=1, pady=10, padx=5)
        
        ttk.Label(frame, text="Monto:", font=("Helvetica", 10)).grid(row=1, column=0, sticky='w', pady=10, padx=5)
        self.entry_amount = ttk.Entry(frame, width=20)
        self.entry_amount.grid(row=1, column=1, sticky='w', pady=10, padx=5)
        
        ttk.Label(frame, text="Categoría:", font=("Helvetica", 10)).grid(row=2, column=0, sticky='w', pady=10, padx=5)
        self.combo_category = ttk.Combobox(frame, state="readonly", width=38)
        self.combo_category.grid(row=2, column=1, sticky='w', pady=10, padx=5)
        
        ttk.Label(frame, text="Fecha:", font=("Helvetica", 10)).grid(row=3, column=0, sticky='w', pady=10, padx=5)
        # Using ttkbootstrap DateEntry
        self.entry_date = DateEntry(frame, width=18, dateformat='%Y-%m-%d', firstweekday=0, bootstyle="primary")
        self.entry_date.grid(row=3, column=1, sticky='w', pady=10, padx=5)
        
        ttk.Label(frame, text="Notas:", font=("Helvetica", 10)).grid(row=4, column=0, sticky='w', pady=10, padx=5)
        self.entry_notes = ttk.Entry(frame, width=40)
        self.entry_notes.grid(row=4, column=1, pady=10, padx=5)
        
        btn_save = ttk.Button(frame, text="Guardar Gasto", command=self.save_expense, bootstyle="success", width=20)
        btn_save.grid(row=5, column=0, columnspan=2, pady=30)
        
        self.refresh_category_combobox()

    def refresh_category_combobox(self):
        categories = self.logic.get_categories() # [(name, budget), ...]
        self.combo_category['values'] = [c[0] for c in categories]
        if categories:
            self.combo_category.current(0)

    def save_expense(self):
        concept = self.entry_concept.get()
        amount = self.entry_amount.get()
        category = self.combo_category.get()
        date = self.entry_date.entry.get()
        notes = self.entry_notes.get()
        
        if not concept or not amount or not category:
            messagebox.showerror("Error", "Concepto, Monto y Categoría son obligatorios")
            return
            
        try:
            float(amount)
        except ValueError:
            messagebox.showerror("Error", "El monto debe ser numérico")
            return
            
        try:
            success, msg = self.logic.add_expense(concept, amount, category, date, notes)
            if success:
                messagebox.showinfo("Éxito", msg)
                self.entry_concept.delete(0, 'end')
                self.entry_amount.delete(0, 'end')
                self.entry_notes.delete(0, 'end')
                
                # Check budget alert
                cat_id_res = self.logic.db.fetch_one("SELECT id FROM categories WHERE name=?", (category,))
                if cat_id_res:
                    total = self.logic.get_total_spent_in_category(cat_id_res[0], date[:7])
                    budget = self.logic.db.fetch_one("SELECT budget FROM categories WHERE id=?", (cat_id_res[0],))[0]
                    if budget > 0 and total > budget:
                        messagebox.showwarning("Alerta de Presupuesto", f"Has excedido el presupuesto para {category} este mes!")
                        
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --- View Tab ---
    def setup_view_tab(self):
        # Filters
        filter_frame = ttk.Labelframe(self.tab_view, text="Filtros", padding=15, bootstyle="secondary")
        filter_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(filter_frame, text="Desde:").pack(side='left', padx=5)
        self.filter_date_start = DateEntry(filter_frame, width=12, dateformat='%Y-%m-%d', firstweekday=0)
        self.filter_date_start.pack(side='left', padx=5)
        
        ttk.Label(filter_frame, text="Hasta:").pack(side='left', padx=5)
        self.filter_date_end = DateEntry(filter_frame, width=12, dateformat='%Y-%m-%d', firstweekday=0)
        self.filter_date_end.pack(side='left', padx=5)
        
        ttk.Button(filter_frame, text="Filtrar", command=self.refresh_view_tab, bootstyle="info-outline").pack(side='left', padx=15)
        
        btn_frame = ttk.Frame(filter_frame)
        btn_frame.pack(side='right')
        ttk.Button(btn_frame, text="Exportar CSV", command=self.export_csv, bootstyle="success-outline").pack(side='right', padx=5)
        ttk.Button(btn_frame, text="Exportar PDF", command=self.export_pdf, bootstyle="danger-outline").pack(side='right', padx=5)

        # Table
        cols = ('ID', 'Concepto', 'Monto', 'Categoría', 'Fecha', 'Notas')
        self.tree = ttk.Treeview(self.tab_view, columns=cols, show='headings', bootstyle="primary")
        
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.column('ID', width=40)
        self.tree.column('Concepto', width=200)
        
        # Scrollbar
        scrolly = ttk.Scrollbar(self.tab_view, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrolly.set)
        
        self.tree.pack(side='left', fill='both', expand=True, padx=(10,0), pady=10)
        scrolly.pack(side='right', fill='y', pady=10, padx=(0,10))

    def refresh_view_tab(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        start = self.filter_date_start.entry.get()
        end = self.filter_date_end.entry.get()
        
        expenses = self.logic.get_expenses(start_date=start, end_date=end)
        
        for exp in expenses:
            # Format amount
            formatted_exp = list(exp)
            formatted_exp[2] = f"${exp[2]:.2f}"
            self.tree.insert("", "end", values=formatted_exp)

    def export_csv(self):
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if filename:
            start = self.filter_date_start.entry.get()
            end = self.filter_date_end.entry.get()
            success, msg = self.reports.generate_excel_csv(filename, start, end)
            messagebox.showinfo("Exportar", msg)

    def export_pdf(self):
        filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
        if filename:
            start = self.filter_date_start.entry.get()
            end = self.filter_date_end.entry.get()
            success, msg = self.reports.generate_pdf(filename, start, end)
            messagebox.showinfo("Exportar", msg)

    # --- Analysis Tab ---
    def setup_analysis_tab(self):
        self.analysis_frame = ttk.Frame(self.tab_analysis)
        self.analysis_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        control_frame = ttk.Labelframe(self.analysis_frame, text="Controles", padding=15)
        control_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(control_frame, text="Mes (YYYY-MM):").pack(side='left')
        self.analysis_month = ttk.Entry(control_frame, width=10)
        self.analysis_month.insert(0, datetime.now().strftime("%Y-%m"))
        self.analysis_month.pack(side='left', padx=10)
        
        ttk.Button(control_frame, text="Actualizar Gráfico", command=self.refresh_analysis_tab, bootstyle="primary").pack(side='left')

        self.figure = plt.Figure(figsize=(8, 6), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, self.analysis_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, pady=10)

    def refresh_analysis_tab(self):
        month = self.analysis_month.get()
        stats = self.logic.get_stats_by_category(month)
        # stats: [(Category, Total), ...]
        
        self.ax.clear()
        if not stats:
            self.ax.text(0.5, 0.5, "No hay datos para este periodo", ha='center')
        else:
            labels = [s[0] for s in stats]
            values = [s[1] for s in stats]
            
            # Simple color cycle
            colors = plt.cm.Paired(range(len(labels)))
            
            self.ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors)
            self.ax.axis('equal') 
            self.ax.set_title(f"Gastos por Categoría - {month}")
        
        self.canvas.draw()

    # --- Settings Tab ---
    def setup_settings_tab(self):
        main_frame = ttk.Frame(self.tab_settings, padding=20)
        main_frame.pack(fill='both', expand=True)

        frame = ttk.Labelframe(main_frame, text="Gestión de Categorías y Presupuestos", padding=20, bootstyle="warning")
        frame.pack(fill='both', expand=True)
        
        # Add new category
        add_frame = ttk.Frame(frame)
        add_frame.pack(fill='x', pady=10)
        ttk.Label(add_frame, text="Nueva Categoría:").pack(side='left')
        self.entry_new_cat = ttk.Entry(add_frame)
        self.entry_new_cat.pack(side='left', padx=5)
        ttk.Label(add_frame, text="Presupuesto:").pack(side='left')
        self.entry_new_budget = ttk.Entry(add_frame, width=10)
        self.entry_new_budget.pack(side='left', padx=5)
        ttk.Button(add_frame, text="Agregar", command=self.add_category, bootstyle="success").pack(side='left', padx=15)
        
        # List and Edit Budget
        self.tree_cats = ttk.Treeview(frame, columns=('Categoría', 'Presupuesto'), show='headings', bootstyle="warning")
        self.tree_cats.heading('Categoría', text='Categoría')
        self.tree_cats.heading('Presupuesto', text='Presupuesto')
        
        scrolly = ttk.Scrollbar(frame, orient="vertical", command=self.tree_cats.yview)
        self.tree_cats.configure(yscrollcommand=scrolly.set)
        
        self.tree_cats.pack(side='left', fill='both', expand=True, pady=10)
        scrolly.pack(side='right', fill='y', pady=10)
        
        edit_frame = ttk.Frame(frame)
        edit_frame.pack(fill='x', pady=15, side='bottom')
        ttk.Label(edit_frame, text="Editar Presupuesto Seleccionado:").pack(side='left')
        self.entry_edit_budget = ttk.Entry(edit_frame, width=10)
        self.entry_edit_budget.pack(side='left', padx=5)
        ttk.Button(edit_frame, text="Actualizar", command=self.update_budget, bootstyle="info").pack(side='left', padx=15)

        self.refresh_settings_list()

    def refresh_settings_list(self):
        for row in self.tree_cats.get_children():
            self.tree_cats.delete(row)
        cats = self.logic.get_categories()
        for c in cats:
            # Format budget
            formatted = (c[0], f"${c[1]:.2f}")
            self.tree_cats.insert("", "end", values=formatted)

    def add_category(self):
        name = self.entry_new_cat.get()
        budget = self.entry_new_budget.get()
        if not budget: budget = 0
        
        if name:
            success, msg = self.logic.add_category(name, budget)
            messagebox.showinfo("Info", msg)
            self.refresh_settings_list()
            self.entry_new_cat.delete(0, 'end')
            self.entry_new_budget.delete(0, 'end')

    def update_budget(self):
        selected = self.tree_cats.selection()
        if not selected:
            return
        item = self.tree_cats.item(selected[0])
        cat_name = item['values'][0]
        new_budget = self.entry_edit_budget.get()
        
        try:
            self.logic.update_budget(cat_name, new_budget)
            self.refresh_settings_list()
            self.entry_edit_budget.delete(0, 'end')
        except Exception as e:
            messagebox.showerror("Error", str(e))
