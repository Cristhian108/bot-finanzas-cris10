import sqlite3
import pandas as pd

def inicializar_db():
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacciones (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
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

def guardar_transaccion(user_id, tipo, categoria, monto):
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()

    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "INSERT INTO transacciones (user_id, fecha, tipo, categoria, monto) VALUES (?, ?, ?, ?, ?)",
        (user_id, fecha_actual, tipo, categoria, monto)
    )

    conexion.commit()
    conexion.close()

def obtener_balance(user_id):
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()
    
    cursor.execute(
        "SELECT SUM(monto) FROM transacciones " 
        "WHERE tipo = 'ingreso' AND user_id = ?",
        (user_id,)
    )
    resultado_ingresos = cursor.fetchall()
    ingresos = 0 
    for fila in resultado_ingresos:
        if fila[0] is not None:
            ingresos += fila[0]
 
    cursor.execute(
        "SELECT SUM(monto) FROM transacciones " 
        "WHERE tipo = 'gasto' AND user_id = ?",
        (user_id,)
    )
    resultado_gastos = cursor.fetchall()
    gastos = 0 
    for fila in resultado_gastos:
        if fila[0] is not None:
            gastos += fila[0]

    conexion.close()
    
    balance = ingresos - gastos
    return ingresos, gastos, balance

def obtener_todas_las_transacciones(user_id):
    conexion = sqlite3.connect("finanzas.db")

    query = (
        "SELECT id, fecha, tipo, categoria, monto "
        "FROM transacciones WHERE user_id = ?"
    )
    df = pd.read_sql_query(query, conexion, params=(user_id,))

    conexion.close()

    df.columns = ["ID", "Fecha", "Tipo", "Categorias", "Monto"]
    return df

def borrar_transacciones(user_id):
    conexion = sqlite3.connect("finanzas.db")
    cursor = conexion.cursor()

    cursor.execute(
        "DELETE FROM transacciones WHERE user_id = ?",
        (user_id,)
    )
    conexion.commit()
    conexion.close()