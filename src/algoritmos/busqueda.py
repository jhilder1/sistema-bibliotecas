# src/algoritmos/busqueda.py
"""
Módulo que implementa algoritmos de búsqueda.
Incluye búsqueda lineal y búsqueda binaria.
"""

from src.models.libro import Libro

def busqueda_lineal_titulo_autor(lista_libros: list[Libro], texto: str) -> list[Libro]:
    """
    Búsqueda lineal por título o autor en una lista de libros.
    Complejidad: O(n) donde n es el número de libros.
    
    Parámetros:
        lista_libros (list[Libro]): Lista de libros donde buscar
        texto (str): Texto a buscar en título o autor
        
    Retorna:
        list[Libro]: Lista de libros que coinciden con la búsqueda
    """
    texto = texto.lower()
    resultados = []
    for libro in lista_libros:
        if texto in libro.titulo.lower() or texto in libro.autor.lower():
            resultados.append(libro)
    return resultados

def busqueda_binaria_isbn(lista_ordenada: list[Libro], isbn: str) -> tuple[bool, int, Libro]:
    """
    Búsqueda binaria en lista ordenada por ISBN.
    Complejidad: O(log n) donde n es el número de libros.
    Requiere que la lista esté ordenada por ISBN.
    
    Parámetros:
        lista_ordenada (list[Libro]): Lista de libros ordenada por ISBN
        isbn (str): ISBN a buscar
        
    Retorna:
        tuple[bool, int, Libro]: 
            - bool: True si se encontró, False en caso contrario
            - int: Índice del libro en la lista (-1 si no se encontró)
            - Libro: Objeto Libro encontrado (None si no se encontró)
    """
    # Asegurar que isbn sea string para comparación
    isbn = str(isbn).strip()
    
    izquierda, derecha = 0, len(lista_ordenada) - 1
    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        isbn_medio = str(lista_ordenada[medio].isbn).strip()
        
        if isbn_medio == isbn:
            return True, medio, lista_ordenada[medio]
        elif isbn_medio < isbn:
            izquierda = medio + 1
        else:
            derecha = medio - 1
    return False, -1, None

