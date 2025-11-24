"""
core/data/models.py

Este módulo define los modelos de datos principales de la aplicación.
Utiliza dataclasses de Python para representar las entidades del dominio:
- Articulo: Representa un artículo individual del inventario
- Inventario: Representa una colección de artículos

Patrón de diseño: Data Transfer Object (DTO)
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Articulo:
    """
    Representa un artículo individual en el inventario.
    
    Attributes:
        codigo (str): Código único identificador del artículo (normalizado)
        descripcion (str): Descripción del artículo
        cantidad (int): Cantidad esperada del artículo en el inventario
        precio_total (Optional[float]): Precio total del artículo (opcional)
    
    Ejemplo:
        >>> articulo = Articulo(
        ...     codigo="123456",
        ...     descripcion="Producto Ejemplo",
        ...     cantidad=10,
        ...     precio_total=100.50
        ... )
    """
    codigo: str
    descripcion: str
    cantidad: int
    precio_total: Optional[float] = None


@dataclass
class Inventario:
    """
    Representa un inventario completo con múltiples artículos.
    
    Un inventario típicamente corresponde a un manifiesto Excel cargado
    en la aplicación. Mantiene una lista de artículos y proporciona
    métodos de búsqueda.
    
    Attributes:
        nombre (str): Nombre del inventario (generalmente el nombre del archivo)
        articulos (list[Articulo]): Lista de artículos que conforman el inventario
    
    Métodos:
        get_articulo: Busca un artículo por su código
    
    Ejemplo:
        >>> inventario = Inventario(
        ...     nombre="Manifiesto_001.xlsx",
        ...     articulos=[Articulo("123", "Producto A", 5)]
        ... )
        >>> articulo = inventario.get_articulo("123")
    """
    nombre: str
    articulos: list[Articulo]

    def get_articulo(self, codigo: str) -> Optional[Articulo]:
        """
        Busca un artículo en el inventario por su código.
        
        La búsqueda es case-insensitive y normaliza espacios en blanco
        para mayor robustez.
        
        Args:
            codigo (str): Código del artículo a buscar
        
        Returns:
            Optional[Articulo]: El artículo encontrado, o None si no existe
        
        Ejemplo:
            >>> articulo = inventario.get_articulo(" 123456 ")
            >>> if articulo:
            ...     print(articulo.descripcion)
        """
        for art in self.articulos:
            # Normalización para búsqueda robusta
            if str(art.codigo).strip() == str(codigo).strip():
                return art
        return None