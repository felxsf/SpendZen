import csv
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

class ReportGenerator:
    def __init__(self, logic_manager):
        self.logic = logic_manager

    def generate_excel_csv(self, filename, start_date=None, end_date=None):
        expenses = self.logic.get_expenses(start_date, end_date)
        # expenses: [(id, concept, amount, category, date, notes), ...]
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['ID', 'Concepto', 'Monto', 'Categoría', 'Fecha', 'Notas'])
                writer.writerows(expenses)
            return True, f"Reporte exportado a {filename}"
        except Exception as e:
            return False, str(e)

    def generate_pdf(self, filename, start_date=None, end_date=None):
        expenses = self.logic.get_expenses(start_date, end_date)
        
        doc = SimpleDocTemplate(filename, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        title = f"Reporte de Gastos"
        if start_date and end_date:
            title += f" ({start_date} a {end_date})"
        
        elements.append(Paragraph(title, styles['Title']))
        elements.append(Spacer(1, 12))
        
        data = [['Concepto', 'Monto', 'Categoría', 'Fecha']]
        total = 0
        for exp in expenses:
            # exp: id, concept, amount, category, date, notes
            data.append([exp[1], f"${exp[2]:.2f}", exp[3], exp[4]])
            total += exp[2]
            
        data.append(['TOTAL', f"${total:.2f}", '', ''])

        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        elements.append(table)
        
        try:
            doc.build(elements)
            return True, f"PDF generado en {filename}"
        except Exception as e:
            return False, str(e)
