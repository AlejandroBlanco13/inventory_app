"""
bootstrap.py

Este módulo garantiza que el proyecto funcione correctamente independientemente
de dónde se ejecute. Asegura que la ruta raíz del proyecto esté en sys.path,
permitiendo imports relativos y absolutos consistentes.

Propósito:
    - Configuración inicial del entorno Python antes de importar otros módulos
    - Resolución de problemas de importación cuando se ejecuta desde diferentes
      ubicaciones o cuando se empaqueta como ejecutable

Uso:
    Este módulo debe ser importado al inicio de cualquier script principal:
    
    >>> import bootstrap  # Debe ser el primer import
    
    Luego se pueden hacer imports normales:
    >>> from core.data.models import Articulo

Nota:
    Este módulo es crítico para el funcionamiento correcto de la aplicación,
    especialmente cuando se ejecuta como ejecutable compilado con PyInstaller.
"""

import sys
import os

# Obtener la ruta absoluta del directorio donde está este archivo (raíz del proyecto)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Insertar la ruta raíz al inicio de sys.path si no está ya presente
# Esto permite que Python encuentre los módulos del proyecto sin importar
# rutas relativas complicadas
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)