# src/models/libro.py
"""
Módulo que define la clase Libro para representar un libro físico en la biblioteca.
"""

class Libro:
    """
    Representa un libro físico en la biblioteca.
    
    Atributos:
        isbn (str): Identificador único del libro (ISBN)
        titulo (str): Título del libro
        autor (str): Nombre del autor
        peso_kg (float): Peso del libro en kilogramos
        valor_cop (int): Valor del libro en pesos colombianos
        categoria (str): Categoría o género del libro
        stock (int): Cantidad de ejemplares disponibles
    
    Métodos:
        __init__: Inicializa un nuevo libro con los atributos proporcionados
        __str__: Retorna representación en string del libro
        __lt__: Compara libros por ISBN (usado para ordenamiento)
        __eq__: Compara si dos libros tienen el mismo ISBN
    """
    
    def __init__(self, isbn: str, titulo: str, autor: str, peso_kg: float, 
                 valor_cop: int, categoria: str = "", stock: int = 1):
        """
        Inicializa un nuevo libro.
        
        Parámetros:
            isbn (str): Identificador único del libro
            titulo (str): Título del libro
            autor (str): Nombre del autor
            peso_kg (float): Peso en kilogramos
            valor_cop (int): Valor en pesos colombianos
            categoria (str, opcional): Categoría del libro. Default: ""
            stock (int, opcional): Cantidad disponible. Default: 1
        """
        self.isbn = isbn.strip()
        self.titulo = titulo.strip()
        self.autor = autor.strip()
        self.peso_kg = peso_kg
        self.valor_cop = valor_cop
        self.categoria = categoria.strip()
        self.stock = stock

    def __str__(self) -> str:
        """
        Retorna representación en string del libro.
        
        Retorna:
            str: String con formato "ISBN | Título - Autor ($Valor)"
        """
        return f"{self.isbn} | {self.titulo} - {self.autor} (${self.valor_cop:,})"

    def __lt__(self, other) -> bool:
        """
        Compara si este libro es menor que otro por ISBN.
        Usado para ordenamiento.
        
        Parámetros:
            other (Libro): Otro libro para comparar
            
        Retorna:
            bool: True si este ISBN es menor que el otro
        """
        return self.isbn < other.isbn

    def __eq__(self, other) -> bool:
        """
        Compara si dos libros tienen el mismo ISBN.
        
        Parámetros:
            other (Libro): Otro libro para comparar
            
        Retorna:
            bool: True si tienen el mismo ISBN
        """
        return self.isbn == other.isbn