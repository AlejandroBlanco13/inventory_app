"""
core/data/validator.py

Este módulo maneja la carga y validación de inventarios desde archivos Excel.
Implementa funciones para normalizar códigos y textos, detectar columnas
automáticamente en archivos Excel, y crear objetos Inventario a partir
de datos externos.

NOTA: Este módulo contiene clases Articulo e Inventario duplicadas.
      Se recomienda usar las definiciones de models.py en el futuro.

Patrón de diseño: Factory (carga de inventarios)
"""

import bootstrap  # Garantiza que sys.path esté correctamente configurado

import pandas as pd
import os
import unicodedata
from typing import Union
from system.audit import logger


# NOTA: Estas clases están duplicadas en models.py
# TODO: Refactorizar para usar solo las clases de models.py
class Articulo:
    """
    Clase simple para representar un artículo.
    
    NOTA: Esta clase está duplicada. Se recomienda usar
          core.data.models.Articulo en su lugar.
    """
    def __init__(self, codigo, descripcion, cantidad):
        self.codigo = codigo
        self.descripcion = descripcion
        self.cantidad = cantidad


class Inventario:
    """
    Clase simple para representar un inventario.
    
    NOTA: Esta clase está duplicada. Se recomienda usar
          core.data.models.Inventario en su lugar.
    """
    def __init__(self, nombre, articulos):
        self.nombre = nombre
        self.articulos = articulos


def normalizar_codigo(codigo_raw: Union[str, int, float, None]) -> str:
    """
    Normaliza un código de artículo para uso consistente en la aplicación.
    
    Esta función limpia y estandariza códigos que pueden venir en diferentes
    formatos (enteros, flotantes, strings) desde archivos Excel o entrada
    del usuario. Elimina espacios, saltos de línea y convierte números
    enteros a su representación sin decimales.
    
    Args:
        codigo_raw: Código en formato crudo (puede ser str, int, float o None)
    
    Returns:
        str: Código normalizado como string. Retorna cadena vacía si el
             código es None o inválido
    
    Ejemplo:
        >>> normalizar_codigo("  123.0  ")
        '123'
        >>> normalizar_codigo(123.0)
        '123'
        >>> normalizar_codigo(None)
        ''
        >>> normalizar_codigo("ABC-123\\n")
        'ABC-123'
    """
    if codigo_raw is None:
        return ""
    
    # Convertir a string y limpiar espacios y saltos de línea
    codigo_str = str(codigo_raw).strip().replace("\n", "").replace("\r", "")
    
    # Intentar convertir a número y luego a entero si es posible
    # Esto elimina ceros decimales innecesarios (ej: "123.0" -> "123")
    try:
        f = float(codigo_str)
        if f.is_integer():
            codigo_str = str(int(f))
    except (ValueError, TypeError):
        # Si no es un número, mantener el string original
        pass
    
    return codigo_str

def normalizar_texto_columna(texto: str) -> str:
    """
    Normaliza el texto de una columna para comparación flexible.
    
    Esta función prepara nombres de columnas de Excel para comparación
    insensible a mayúsculas/minúsculas, acentos y espacios extra.
    Utiliza normalización Unicode NFD (Canonical Decomposition) para
    eliminar acentos y caracteres diacríticos.
    
    Args:
        texto (str): Texto original de la columna
    
    Returns:
        str: Texto normalizado en minúsculas, sin acentos, sin espacios extra
    
    Ejemplo:
        >>> normalizar_texto_columna("  ARTÍCULO  ")
        'articulo'
        >>> normalizar_texto_columna("Cantidad Base")
        'cantidad base'
        >>> normalizar_texto_columna("Descripción   del   Artículo")
        'descripcion del articulo'
    """
    # Convertir a minúsculas y eliminar espacios iniciales/finales
    texto = str(texto).strip().lower()
    
    # Normalizar espacios múltiples a un solo espacio
    texto = " ".join(texto.split())
    
    # Normalización Unicode: eliminar acentos y caracteres diacríticos
    # NFD (Normalization Form Decomposed) separa caracteres base de diacríticos
    # Luego filtramos los caracteres de marca (Mn = Mark, Nonspacing)
    texto = ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )
    
    return texto

def cargar_inventario_excel(path: str) -> Inventario:
    """
    Carga un inventario desde un archivo Excel.
    
    Esta función implementa el patrón Factory para crear objetos Inventario
    desde archivos Excel. Realiza las siguientes operaciones:
    
    1. Detecta automáticamente las columnas relevantes (código, descripción, cantidad)
    2. Normaliza los datos durante la carga
    3. Valida y filtra filas inválidas
    4. Crea objetos Articulo y los agrega al Inventario
    
    La detección de columnas es flexible y busca variaciones comunes de nombres:
    - Código: "artículo", "#registro", "registro"
    - Descripción: "descripción", "descripción artículo"
    - Cantidad: "cantidad", "existencia teórica"
    
    Args:
        path (str): Ruta completa al archivo Excel (.xls o .xlsx)
    
    Returns:
        Inventario: Objeto Inventario con los artículos cargados del archivo
    
    Raises:
        FileNotFoundError: Si el archivo no existe
        ValueError: Si no se encuentran las columnas requeridas en el archivo
        Exception: Para otros errores durante la lectura del Excel
    
    Ejemplo:
        >>> inventario = cargar_inventario_excel("manifiesto.xlsx")
        >>> print(f"Cargados {len(inventario.articulos)} artículos")
    
    Nota:
        - Intenta leer con header en fila 0 y 1 si falla el primero
        - Descarta filas sin código, descripción o con cantidad <= 0
        - Los códigos se normalizan automáticamente
    """
    df, col_codigo, col_descripcion, col_cantidad = None, None, None, None

    # Intentar leer el Excel con diferentes configuraciones de header
    # Algunos archivos tienen el header en la fila 0, otros en la fila 1
    for h in [0, 1]:
        try:
            # Leer el archivo Excel con pandas
            temp = pd.read_excel(path, header=h)
            
            # Eliminar columnas sin nombre (generadas automáticamente por pandas)
            temp = temp.loc[:, ~temp.columns.astype(str).str.contains('^Unnamed')]

            # Normalizar nombres de columnas para comparación flexible
            columnas_norm = {c: normalizar_texto_columna(c) for c in temp.columns}

            # Lista de posibles nombres para cada tipo de columna
            # Estos nombres se buscan después de normalización
            candidatos_codigo = ["articulo", "#registro", "registro"]
            candidatos_descripcion = ["descripcion", "descripcion articulo"]
            candidatos_cantidad = ["cantidad", "existencia teorica"]

            # Buscar columnas usando nombres normalizados
            # next() retorna el primer match o None si no encuentra nada
            col_codigo = next((c for c, name in columnas_norm.items()
                               if any(name.startswith(x) for x in candidatos_codigo)), None)
            col_descripcion = next((c for c, name in columnas_norm.items()
                                    if any(x in name for x in candidatos_descripcion)), None)
            col_cantidad = next((c for c, name in columnas_norm.items()
                                 if any(name.startswith(x) for x in candidatos_cantidad)), None)

            # Si encontramos las tres columnas requeridas, usar este DataFrame
            if col_codigo and col_cantidad and col_descripcion:
                df = temp
                break  # Salir del loop, encontramos una configuración válida
        except Exception as e:
            logger.error(f"Error leyendo {path} con header={h}: {e}")
            continue  # Intentar con el siguiente header

    # Validar que se encontraron las columnas requeridas
    if df is None:
        logger.error(f"No se encontraron columnas clave en {path}. Columnas detectadas: {list(temp.columns)}")
        raise ValueError(f"No se encontraron columnas clave en {path}")

    # Procesar cada fila del DataFrame y crear objetos Articulo
    articulos = []
    descartados = 0

    for index, row in df.iterrows():
        # Extraer y normalizar datos de cada columna
        codigo = normalizar_codigo(row.get(col_codigo))
        descripcion = str(row.get(col_descripcion) or "").strip()
        cantidad_raw = row.get(col_cantidad)

        # Procesar cantidad: convertir a entero con manejo de errores
        cantidad = 0
        if pd.notna(cantidad_raw):  # Verificar que no sea NaN/None
            try:
                # Convertir a float primero para manejar strings numéricos
                # Luego a int para eliminar decimales
                cantidad = int(float(cantidad_raw))
            except (ValueError, TypeError) as e:
                logger.warning(f"Cantidad inválida en {path} fila={index}: {cantidad_raw} → {e}")
                cantidad = 0

        # Validar que la fila tenga datos suficientes para crear un artículo
        # Se requiere: código válido, descripción no vacía, cantidad > 0
        if codigo and descripcion and cantidad > 0:
            articulos.append(Articulo(codigo, descripcion, cantidad))
        else:
            descartados += 1

    # Registrar información sobre filas descartadas
    if descartados > 0:
        logger.info(f"{descartados} filas descartadas en {path} (sin descripción o cantidad <= 0)")

    # Crear objeto Inventario con el nombre del archivo y los artículos cargados
    nombre = os.path.basename(path)
    logger.info(f"Inventario {nombre} cargado con {len(articulos)} artículos válidos")
    return Inventario(nombre, articulos)