import sqlite3
import pandas as pd

def inicializar_db():
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacciones (
            id INTEGER PRIMARY KEY,
            fecha TEXT,
            tipo TEXT,
            categoria TEXT,
            monto REAL
        )
    """)

    conexion.commit()
    conexion.close()
    print("Base de datos lista y conectada.")

from datetime import datetime

def guardar_transaccion(tipo, categoria, monto):
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()

    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "INSERT INTO transacciones (fecha, tipo, categoria, monto) VALUES (?, ?, ?, ?)",
        (fecha_actual, tipo, categoria, monto)
    )

    conexion.commit()
    conexion.close()

def obtener_balance():
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()
    
    cursor.execute("SELECT SUM(monto) FROM transacciones WHERE tipo = 'ingreso'")
    resultado_ingresos = cursor.fetchall()
    ingresos = 0 
    for fila in resultado_ingresos:
        if fila[0] is not None:
            ingresos += fila[0]
 
    
    cursor.execute("SELECT SUM(monto) FROM transacciones WHERE tipo = 'gasto'")
    resultado_gastos = cursor.fetchall()
    gastos = 0 
    for fila in resultado_gastos:
        if fila[0] is not None:
            gastos += fila[0]

    conexion.close()
    
    balance = ingresos - gastos
    return ingresos, gastos, balance

def obtener_todas_las_transacciones():
    conexion = sqlite3.connect("finanzas.db")

    query = "SELECT * FROM transacciones"
    df = pd.read_sql_query(query, conexion)

    conexion.close()

    df.columns = ["ID", "Fecha", "Tipo", "Categorias", "Monto"]
    return df

def borrar_transacciones():
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM transacciones")
    conexion.commit()
    conexion.close()