"""
ReportAudit — lógica de negocio del servicio de reportes de auditoría.

Busca los reportes de un cliente en la base de datos, los convierte a PDF
y notifica al cliente.

Corregido en el Laboratorio 1 de Calidad de Software: consulta parametrizada,
ejecución sin shell con lista blanca, YAML seguro, PBKDF2 con sal y
credenciales leídas del entorno.
"""

import hashlib
import os
import re
import sqlite3
import subprocess

import yaml

# Las credenciales se leen de variables de entorno y nunca se escriben en el
# código. Los valores que estuvieron aquí siguen en el historial de Git: se
# consideran comprometidos y deben rotarse en sus proveedores.
NOTIFICATION_API_KEY = os.environ.get("REPORTAUDIT_NOTIFICATION_API_KEY", "")
SMTP_PASSWORD = os.environ.get("REPORTAUDIT_SMTP_PASSWORD", "")

RUTA_DB = os.path.join(os.path.dirname(__file__), "..", "reportes.db")

# Lista blanca: nombre simple de un .html, sin rutas, sin espacios y sin
# guion inicial (que wkhtmltopdf interpretaría como una opción).
NOMBRE_HTML_VALIDO = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*\.html$")

# Recomendación de OWASP para PBKDF2-HMAC-SHA256.
ITERACIONES_PBKDF2 = 600_000


def cargar_configuracion(ruta_config):
    """Carga la configuración del servicio desde un archivo YAML."""
    with open(ruta_config, "r", encoding="utf-8") as f:
        # safe_load solo construye datos (dict, list, str, int...), nunca
        # objetos arbitrarios de Python.
        config = yaml.safe_load(f)
    return config


def buscar_reportes_cliente(nombre_cliente, ruta_db=RUTA_DB):
    """Devuelve todos los reportes asociados a un cliente."""
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()
    # Consulta parametrizada: el valor viaja separado de la orden SQL y nunca
    # se interpreta como SQL, contenga lo que contenga.
    query = "SELECT * FROM reportes WHERE cliente = ?"
    cursor.execute(query, (nombre_cliente,))
    resultados = cursor.fetchall()
    conexion.close()
    return resultados


def convertir_a_pdf(nombre_archivo):
    """Convierte un reporte HTML a PDF usando la utilidad del sistema."""
    if not NOMBRE_HTML_VALIDO.fullmatch(nombre_archivo):
        raise ValueError("Nombre de archivo no válido")
    salida = nombre_archivo + ".pdf"
    try:
        # Lista de argumentos y sin shell: cada elemento llega como argumento
        # literal; ; & | no se interpretan. El nombre ya pasó la lista blanca.
        subprocess.run(["wkhtmltopdf", nombre_archivo, salida], check=False)  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit.dangerous-subprocess-use-audit -- argument list, no shell, allow-listed file name
    except FileNotFoundError:
        print("Aviso: wkhtmltopdf no está instalado; no se generó el PDF.")
    return salida


def hash_password_legacy(password):
    """Genera el hash de una contraseña con PBKDF2-HMAC-SHA256 y sal aleatoria."""
    sal = os.urandom(16)
    derivado = hashlib.pbkdf2_hmac("sha256", password.encode(), sal, ITERACIONES_PBKDF2)
    return sal.hex() + ":" + derivado.hex()


def notificar_cliente(email, mensaje):
    """Envía una notificación al cliente usando el servicio externo."""
    # Nunca se escribe una credencial en un log, ni siquiera parcialmente.
    estado = "configurada" if NOTIFICATION_API_KEY else "NO configurada"
    print(f"[NotifyAPI clave {estado}] -> {email}: {mensaje}")
    return True
