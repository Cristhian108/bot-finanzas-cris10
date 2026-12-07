Tu Gestor de Gastos (Telegram Bot)

Un bot de Telegram diseñado para ayudar a los usuarios a llevar un control sencillo y rápido de sus finanzas personales, sin necesidad de instalar aplicaciones complejas.

¿Qué problema resuelve?

Llevar el control de los ingresos y gastos diarios suele ser tedioso. Este bot elimina esa fricción permitiendo al usuario registrar sus transacciones directamente desde Telegram y generando un reporte en Excel a fin de mes para su contabilidad personal.

Características principales

· Registro rápido: Comandos /gasto e /ingreso con categorías interactivas mediante botones.
· Resumen al instante: El comando /resumen calcula el balance total en tiempo real.
· Exportación a Excel: El comando /excel genera y envía un archivo .xlsx con todas las transacciones y el resumen financiero.
· Limpieza mensual: Comando /borrar (con confirmación) para iniciar un nuevo ciclo de registro.

Tecnologías utilizadas

· Python 3
· python-telegram-bot (Para la interacción con la API de Telegram)
· PostgreSQL (Neon)
· Psycopg2
· Pandas y Openpyxl (Para la generación de los reportes en Excel)
· Render (Para el despliegue en la nube 24/7)

¿Cómo funciona?

El bot utiliza una base de datos activa en la nube, la tabla se crea al arrancar. Cuando el usuario interactúa con el bot, este guarda sus datos separados por su ID de Telegram y, al solicitar un reporte, utiliza Pandas para estructurar la información en un archivo Excel, el cual es enviado de vuelta por Telegram.

Pruébalo en vivo

Puedes interactuar con el bot directamente en Telegram aquí: @Cris10Finanzas_bot

(Nota: Al estar alojado en el plan gratuito de Render, el bot puede tardar hasta 50 segundos en "despertar" si ha estado inactivo).