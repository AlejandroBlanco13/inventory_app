"""
core/logic/reporter.py

Este módulo maneja la generación de reportes en formato Excel.
Compara los resultados del escaneo con el inventario base y genera
un archivo Excel con tres hojas separadas: Faltantes, Sobrantes y
No Encontrados.

Patrón de diseño: Template Method (estructura de exportación definida)
"""

import pandas as pd
from typing import Dict


def exportar_resultados_completo(escaner, no_encontrados_contador: Dict[str, int], path: str) -> None:
    """
    Exporta los resultados de la comparación de inventario a un archivo Excel.
    
    Esta función genera un archivo Excel con tres hojas de trabajo:
    1. "Faltantes": Artículos del inventario base que fueron escaneados
                    menos veces de las esperadas
    2. "Sobrantes": Artículos del inventario base que fueron escaneados
                    más veces de las esperadas
    3. "No Encontrados": Códigos escaneados que no existen en el inventario base
    
    Args:
        escaner: Objeto Escaner que contiene el inventario base y el
                 diccionario de códigos escaneados
        no_encontrados_contador (Dict[str, int]): Diccionario que mapea
                 códigos no encontrados a la cantidad de veces escaneados
        path (str): Ruta completa del archivo Excel donde se guardará el reporte
    
    Raises:
        IOError: Si no se puede escribir el archivo Excel
        Exception: Para otros errores durante la generación del reporte
    
    Ejemplo:
        >>> escaner = Escaner(inventario)
        >>> no_encontrados = {"999999": 3}
        >>> exportar_resultados_completo(
        ...     escaner,
        ...     no_encontrados,
        ...     "reporte_inventario.xlsx"
        ... )
    
    Nota:
        El archivo Excel se crea/sobrescribe en la ruta especificada.
        Si el archivo existe, será reemplazado completamente.
    """
    # Inicializar listas para almacenar datos de cada categoría
    datos_faltantes = []      # Artículos con escaneos insuficientes
    datos_sobrantes = []      # Artículos con escaneos excesivos
    datos_no_encontrados = [] # Códigos escaneados que no están en el inventario base

    # Crear diccionario para acceso rápido: codigo -> cantidad base
    codigos_base = {art.codigo: art.cantidad for art in escaner.inventario.articulos}

    # Procesar códigos del inventario base: identificar faltantes y sobrantes
    for codigo, base in codigos_base.items():
        escaneado = escaner.encontrados.get(codigo, 0)  # 0 si no fue escaneado
        
        # Artículo faltante: se escaneó menos de lo esperado
        if escaneado < base:
            datos_faltantes.append({
                "Código": codigo,
                "Cantidad Base": base,
                "Escaneados": escaneado
            })
        # Artículo sobrante: se escaneó más de lo esperado
        elif escaneado > base:
            datos_sobrantes.append({
                "Código": codigo,
                "Cantidad Base": base,
                "Escaneados": escaneado
            })
        # Si escaneado == base, no se agrega a ninguna lista (está completo)

    # Procesar códigos escaneados que no existen en el inventario base
    for codigo, cantidad in no_encontrados_contador.items():
        datos_no_encontrados.append({
            "Código": codigo,
            "Cantidad Escaneada": cantidad
        })

    # Generar archivo Excel con múltiples hojas
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        # Convertir listas de diccionarios a DataFrames de pandas
        df_faltantes = pd.DataFrame(datos_faltantes)
        df_sobrantes = pd.DataFrame(datos_sobrantes)
        df_no_encontrados = pd.DataFrame(datos_no_encontrados)

        # Escribir cada DataFrame en una hoja separada
        # index=False evita incluir el índice de pandas como columna
        df_faltantes.to_excel(writer, sheet_name="Faltantes", index=False)
        df_sobrantes.to_excel(writer, sheet_name="Sobrantes", index=False)
        df_no_encontrados.to_excel(writer, sheet_name="No Encontrados", index=False)