# src/gestores/gestor_libros.py
"""
Módulo que gestiona las operaciones CRUD de libros.
"""

from src.models.libro import Libro
from src.estructuras.inventario import GestorInventario
from src.utils.persistencia import guardar_libros_csv

class GestorLibros:
    """
    Gestiona todas las operaciones relacionadas con libros.
    Implementa operaciones CRUD: Crear, Leer, Actualizar, Eliminar.
    
    Atributos:
        inventario (GestorInventario): Gestor del inventario de libros
    
    Métodos:
        crear_libro: Crea un nuevo libro
        modificar_libro: Modifica los datos de un libro
        eliminar_libro: Elimina un libro del inventario
        buscar_libro: Busca un libro por ISBN
    """
    
    def __init__(self, inventario: GestorInventario):
        """
        Inicializa el gestor de libros.
        
        Parámetros:
            inventario (GestorInventario): Gestor del inventario
        """
        self.inventario = inventario
    
    def crear_libro(self, isbn: str, titulo: str, autor: str, peso_kg: float,
                   valor_cop: int, categoria: str = "", stock: int = 1) -> tuple[bool, str]:
        """
        Crea un nuevo libro y lo agrega al inventario.
        
        Parámetros:
            isbn (str): Identificador único del libro
            titulo (str): Título del libro
            autor (str): Nombre del autor
            peso_kg (float): Peso en kilogramos
            valor_cop (int): Valor en pesos colombianos
            categoria (str, opcional): Categoría del libro
            stock (int, opcional): Cantidad disponible
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        isbn = isbn.strip()
        
        if not isbn or not titulo or not autor:
            return False, "ISBN, título y autor son obligatorios"
        
        # Verificar si el libro ya existe
        encontrado, _, _ = self.inventario.buscar_por_isbn_binaria(isbn)
        if encontrado:
            return False, f"El libro con ISBN '{isbn}' ya existe"
        
        try:
            libro = Libro(isbn, titulo, autor, peso_kg, valor_cop, categoria, stock)
            self.inventario.agregar_libro(libro)
            # Guardar todos los libros en CSV para persistencia
            guardar_libros_csv(self.inventario.general)
            return True, f"Libro '{titulo}' creado exitosamente"
        except Exception as e:
            return False, f"Error al crear el libro: {str(e)}"
    
    def modificar_libro(self, isbn: str, titulo: str = None, autor: str = None,
                       peso_kg: float = None, valor_cop: int = None,
                       categoria: str = None, stock: int = None) -> tuple[bool, str]:
        """
        Modifica los datos de un libro existente.
        
        Parámetros:
            isbn (str): ISBN del libro a modificar
            titulo (str, opcional): Nuevo título
            autor (str, opcional): Nuevo autor
            peso_kg (float, opcional): Nuevo peso
            valor_cop (int, opcional): Nuevo valor
            categoria (str, opcional): Nueva categoría
            stock (int, opcional): Nuevo stock
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if not encontrado:
            return False, f"Libro con ISBN '{isbn}' no existe"
        
        if titulo is not None:
            libro.titulo = titulo.strip()
        if autor is not None:
            libro.autor = autor.strip()
        if peso_kg is not None:
            libro.peso_kg = peso_kg
        if valor_cop is not None:
            libro.valor_cop = valor_cop
        if categoria is not None:
            libro.categoria = categoria.strip()
        if stock is not None:
            libro.stock = stock
        
        # Reordenar el inventario ordenado después de modificar
        from src.algoritmos.ordenamiento import insercion_ordenar
        insercion_ordenar(self.inventario.ordenado)
        
        # Guardar todos los libros en CSV para persistencia
        guardar_libros_csv(self.inventario.general)
        
        return True, f"Libro '{libro.titulo}' modificado exitosamente"
    
    def eliminar_libro(self, isbn: str) -> tuple[bool, str]:
        """
        Elimina un libro del inventario.
        
        Parámetros:
            isbn (str): ISBN del libro a eliminar
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        encontrado, idx_ordenado, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if not encontrado:
            return False, f"Libro con ISBN '{isbn}' no existe"
        
        titulo = libro.titulo
        
        # Eliminar de la lista general
        for i, lib in enumerate(self.inventario.general):
            if lib.isbn == isbn:
                self.inventario.general.pop(i)
                break
        
        # Eliminar de la lista ordenada
        if idx_ordenado >= 0:
            self.inventario.ordenado.pop(idx_ordenado)
        
        # Guardar todos los libros en CSV para persistencia
        guardar_libros_csv(self.inventario.general)
        
        return True, f"Libro '{titulo}' eliminado exitosamente"




