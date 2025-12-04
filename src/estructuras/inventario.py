# src/estructuras/inventario.py
"""
Módulo que gestiona el inventario de libros.
Mantiene dos listas maestras: una desordenada y otra ordenada por ISBN.
"""

from src.models.libro import Libro
from src.algoritmos.ordenamiento import insercion_ordenar
from src.algoritmos.busqueda import busqueda_binaria_isbn, busqueda_lineal_titulo_autor

class GestorInventario:
    """
    Gestiona el inventario de libros manteniendo dos listas maestras.
    
    Atributos:
        general (list[Libro]): Lista desordenada que refleja el orden de carga
        ordenado (list[Libro]): Lista siempre ordenada por ISBN (ascendente)
    
    Métodos:
        agregar_libro: Agrega un libro a ambas listas
        buscar_por_isbn_binaria: Busca un libro por ISBN usando búsqueda binaria
        buscar_lineal_titulo_autor: Busca libros por título o autor usando búsqueda lineal
    """
    
    def __init__(self):
        """Inicializa el gestor de inventario con dos listas vacías."""
        self.general = []          # Lista desordenada (orden de carga)
        self.ordenado = []         # Siempre ordenado por ISBN

    def agregar_libro(self, libro: Libro):
        """
        Agrega un libro al inventario.
        Lo agrega a ambas listas y mantiene la lista ordenada actualizada.
        
        Parámetros:
            libro (Libro): Objeto Libro a agregar
        """
        self.general.append(libro)
        self.ordenado.append(libro)
        insercion_ordenar(self.ordenado)  # Mantiene ordenado usando ordenamiento por inserción

    def buscar_por_isbn_binaria(self, isbn: str) -> tuple[bool, int, Libro]:
        """
        Busca un libro por ISBN usando búsqueda binaria en la lista ordenada.
        Complejidad: O(log n)
        
        Parámetros:
            isbn (str): ISBN del libro a buscar
            
        Retorna:
            tuple[bool, int, Libro]: (encontrado, índice, libro)
        """
        return busqueda_binaria_isbn(self.ordenado, isbn)

    def buscar_lineal_titulo_autor(self, texto: str) -> list[Libro]:
        """
        Busca libros por título o autor usando búsqueda lineal en la lista general.
        Complejidad: O(n)
        
        Parámetros:
            texto (str): Texto a buscar en título o autor
            
        Retorna:
            list[Libro]: Lista de libros que coinciden
        """
        return busqueda_lineal_titulo_autor(self.general, texto)