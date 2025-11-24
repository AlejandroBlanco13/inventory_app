"""
core/logic/comparer.py

Este módulo contiene la lógica de comparación y escaneo de artículos.
La clase Escaner es responsable de rastrear los códigos escaneados y
mantener un contador de las cantidades escaneadas para compararlas
con las cantidades base del inventario.

Patrón de diseño: State (mantiene estado de escaneos)
"""


class Escaner:
    """
    Gestiona el proceso de escaneo de códigos de artículos.
    
    Esta clase mantiene el estado de los códigos escaneados durante
    una sesión de inventario. Permite registrar escaneos y comparar
    las cantidades escaneadas con las cantidades base del inventario.
    
    Attributes:
        inventario: Referencia al inventario base contra el cual se comparan
                    los escaneos
        encontrados (dict[str, int]): Diccionario que mapea códigos de
                    artículos a la cantidad de veces que han sido escaneados
    
    Ejemplo:
        >>> escaner = Escaner(inventario)
        >>> escaner.escanear("123456")  # Primer escaneo
        >>> escaner.escanear("123456")  # Segundo escaneo del mismo código
        >>> cantidad = escaner.encontrados.get("123456")  # Retorna 2
    """
    
    def __init__(self, inventario):
        """
        Inicializa un nuevo escáner para un inventario dado.
        
        Args:
            inventario: Objeto Inventario que contiene los artículos base
                       para comparación
        """
        self.inventario = inventario
        # Diccionario: codigo (str) -> cantidad escaneada (int)
        self.encontrados = {}

    def escanear(self, codigo: str) -> None:
        """
        Registra el escaneo de un código de artículo.
        
        Este método incrementa el contador de escaneos para el código dado.
        Si es la primera vez que se escanea el código, se inicializa el
        contador en 0 antes de incrementarlo.
        
        Args:
            codigo (str): Código del artículo escaneado
        
        Nota:
            El código debe estar normalizado antes de llamar a este método.
            Ver: normalizar_codigo() en validator.py
        
        Ejemplo:
            >>> escaner.escanear("123456")
            >>> escaner.encontrados["123456"]  # Retorna 1
            >>> escaner.escanear("123456")
            >>> escaner.encontrados["123456"]  # Retorna 2
        """
        # Inicializar contador si es la primera vez que se escanea
        if codigo not in self.encontrados:
            self.encontrados[codigo] = 0
        # Incrementar contador de escaneos
        self.encontrados[codigo] += 1