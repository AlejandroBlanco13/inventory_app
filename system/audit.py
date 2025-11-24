"""
system/audit.py

Sistema de logging centralizado para la aplicación.
Implementa el patrón Singleton para proporcionar un logger único y
configurado globalmente accesible desde cualquier módulo.

Características:
    - Archivos de log rotativos por fecha (un archivo por día)
    - Logging simultáneo a archivo y consola
    - Formato estandarizado con timestamps y niveles
    - Codificación UTF-8 para soporte de caracteres especiales

Patrón de diseño: Singleton (logger único para toda la aplicación)

Uso:
    >>> from system.audit import logger
    >>> logger.info("Mensaje informativo")
    >>> logger.error("Mensaje de error")
    >>> logger.warning("Mensaje de advertencia")
"""

import logging
import os
from datetime import datetime

# Detectar ruta raíz del proyecto (subir un nivel desde system/)
# Esto funciona tanto cuando se ejecuta desde el código fuente como desde el ejecutable
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Crear directorio de logs en la raíz del proyecto si no existe
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Nombre del archivo de log con formato: app_YYYYMMDD.log
# Un nuevo archivo se crea cada día automáticamente
LOG_FILE = os.path.join(LOG_DIR, f"app_{datetime.now().strftime('%Y%m%d')}.log")

# Configurar el sistema de logging
logging.basicConfig(
    level=logging.INFO,  # Nivel mínimo de log (INFO, WARNING, ERROR, CRITICAL)
    format="%(asctime)s [%(levelname)s] %(message)s",  # Formato: timestamp [LEVEL] mensaje
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),  # Escribir a archivo
        logging.StreamHandler()  # Escribir a consola/stdout
    ]
)

# Crear y exportar logger singleton
# Todos los módulos que importen este logger compartirán la misma instancia
logger = logging.getLogger("inventory_app")