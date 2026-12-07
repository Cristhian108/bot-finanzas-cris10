from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove
from database import guardar_transaccion, inicializar_db, obtener_balance, obtener_todas_las_transacciones, borrar_transacciones
import pandas as pd
import os
import math

TOKEN = os.environ.get("TOKEN")

async def start(update, context):
    mensaje_bienvenida = (
        "Bienvenido a Tu Gestor de Gastos!\n\n" 
        "Soy tu asistente financiero personal en Telegram. Estoy aqui para ayudarte a llevar el control "
        "de tus ingresos y gastos de forma sencilla.\n\n"
        "Que puedo hacer por ti?\n"
        "/gasto - Registra una salida de dinero.\n"
        "/ingreso - Registra una entrada de dinero\n"
        "/resumen - Muestra tus totales del mes actual.\n"
        "/excel - Te envia un reporte completo en Excel.\n" 
        "/borrar - Reinicia la base de datos para empezar un nuevo mes.\n\n" 
        "Consejo: Antes de usar /borrar al final del mes, asegurate de usar /excel "
        "para guardar tu reporte y no perder tu historial financiero"
    )
    await update.message.reply_text(mensaje_bienvenida)

async def registrar_gasto(update, context):
    context.user_data.clear()
    context.user_data["tipo_transaccion"] = "gasto"
    categorias = [["Comida", "Bills"], ["Entretenimiento", "Inversiones"], ["Transporte", "Otros"]]
    context.user_data["categorias"] = categorias
    teclado = ReplyKeyboardMarkup(categorias, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text(
        "A que categoria corresponde este gasto?",
        reply_markup=teclado
    )

async def registrar_ingreso(update, context):
    context.user_data.clear()
    context.user_data['tipo_transaccion'] = "ingreso"
    categorias = [["Salario", "Negocios"], ["Ventas", "Regalos"], ["Bonos", "Otros"]]
    context.user_data["categorias"] = categorias
    teclado = ReplyKeyboardMarkup(categorias, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text(
        "A que categoria corresponde este ingreso",
        reply_markup=teclado
    )

async def recibir_mensaje(update, context):
    texto = update.message.text
    user_id = update.effective_user.id

    if "tipo_transaccion" not in context.user_data:
        await update.message.reply_text(
            "Para registrar algo, usa /gasto o /ingreso."
        )
        return

    opciones = context.user_data["categorias"]
    if "categoria" not in context.user_data:
        if not any(texto in fila for fila in opciones):
            await update.message.reply_text(
                "Elige una categoria usando botones. "
                "Si no los ves, repite /gasto o /ingreso."
            )
            return
        
        context.user_data["categoria"] = texto
        await update.message.reply_text(
            f"Has elegido {context.user_data['categoria']}. Ahora, por favor, ingresa el monto.",
            reply_markup=ReplyKeyboardRemove()    
        ) 

    else:
        categoria_guardada = context.user_data["categoria"]
        tipo = context.user_data.get("tipo_transaccion", "gasto")
        
        try:
            monto = float(texto)
            if not math.isfinite(monto) or monto <= 0:
                await update.message.reply_text(
                    "Ingresa un numero mayor que 0 (ej: 500)."
                )
                return
            guardar_transaccion(user_id, tipo, categoria_guardada, monto)

            await update.message.reply_text(f"Has registrado un {tipo} de {monto}$ en la categoria {categoria_guardada}!")

            del context.user_data["categoria"]
            if "tipo_transaccion" in context.user_data:
                del context.user_data["tipo_transaccion"]
        except ValueError:
            await update.message.reply_text("Error: Eso no es un numero. Por favor, ingresa solo el monto (ej: 500).")

async def resumen(update, context):
    user_id = update.effective_user.id
    ingresos, gastos, balance = obtener_balance(user_id)

    await update.message.reply_text(
        f" **Resumen de tus finanzas:**\n\n"
        f" Ingresos: {ingresos}$\n"
        f" Gastos: {gastos}$\n"
        f" Balance: {balance}$"
    )

async def enviar_excel(update, context):
    user_id = update.effective_user.id
    df = obtener_todas_las_transacciones(user_id)
    ingresos, gastos, balance = obtener_balance(user_id)
    
    nombre_archivo = f"Reporte_Finanzas_{user_id}.xlsx"
    
    with pd.ExcelWriter(nombre_archivo, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Reporte')
        
        fila_inicio = len(df) + 3
        
        resumen = pd.DataFrame({
            "Resumen Final": ["Total Ingresos", "Total Gastos", "Balance Neto"],
            "Monto": [ingresos, gastos, balance]
        })
        resumen.to_excel(writer, index=False, sheet_name='Reporte', startrow=fila_inicio)
    
    with open(nombre_archivo, "rb") as archivo:
        await update.message.reply_document(document=archivo)

async def comando_borrar(update, context):
    context.user_data["borrado_pendiente"] = True
    await update.message.reply_text(
        "Estas seguro de que quieres borrar todos los datos del mes?\n"
        "Si no has guardado tu Excel, perderás la información.\n"
        "Escribe /confirmar_borrado para proceder."
    )

async def confirmar_borrado(update, context):
    if not context.user_data.get("borrado_pendiente"):
        await update.message.reply_text("Primero usa /borrar.")
        return
    
    user_id = update.effective_user.id
    context.user_data.pop("borrado_pendiente", None)

    borrar_transacciones(user_id)
    await update.message.reply_text(
        "Base de datos reiniciada!\n"
        "Ya puedes empezar a registrar tus finanzas del nuevo mes."
    )

def main(): 

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("gasto", registrar_gasto))
    app.add_handler(CommandHandler("ingreso", registrar_ingreso))
    app.add_handler(CommandHandler("resumen", resumen))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_mensaje))
    app.add_handler(CommandHandler("excel", enviar_excel))
    app.add_handler(CommandHandler("borrar", comando_borrar))
    app.add_handler(CommandHandler("confirmar_borrado", confirmar_borrado))
    inicializar_db()

    print("Bot encendido...")
    app.run_polling()

from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")
        
    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

def run_server():
    port = 8080
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

threading.Thread(target=run_server, daemon=True).start()

if __name__ == "__main__":
    main()