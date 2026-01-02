# SpendZen - Gestor de Gastos Personales

Aplicación de escritorio en Python para el análisis y gestión de gastos personales.

## Características

- Registro de gastos detallado (concepto, monto, categoría, fecha, notas).
- Visualización de movimientos con filtros.
- Análisis gráfico de gastos por categoría.
- Gestión de presupuestos y alertas.
- Exportación de reportes a PDF y CSV.
- Almacenamiento local en SQLite.

## Requisitos

- Python 3.8+
- Librerías listadas en `requirements.txt`

## Instalación

1. Clonar el repositorio o descargar el código.
2. Crear un entorno virtual (opcional pero recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```
3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Uso

Ejecutar el archivo principal:

```bash
python main.py
```

## Estructura del Proyecto

- `main.py`: Punto de entrada.
- `spendzen/`: Paquete principal.
  - `database.py`: Gestión de base de datos SQLite.
  - `logic.py`: Lógica de negocio.
  - `gui.py`: Interfaz gráfica (Tkinter).
  - `reports.py`: Generación de reportes.

## Datos de Prueba

La aplicación inicializa categorías por defecto (Alimentación, Transporte, etc.). Puede agregar gastos desde la pestaña "Registrar Gasto" para probar las funcionalidades.
