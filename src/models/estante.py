# src/models/estante.py
"""
Módulo que define la clase Estante para representar un estante de la biblioteca.
"""

class Estante:
    """
    Representa un estante físico en la biblioteca.
    
    Atributos:
        id_estante (str): Identificador único del estante
        capacidad_max_kg (float): Capacidad máxima de peso en kilogramos
        libros_asignados (list): Lista de libros asignados al estante
    
    Métodos:
        __init__: Inicializa un nuevo estante
        agregar_libro: Agrega un libro al estante si hay capacidad
        remover_libro: Remueve un libro del estante
        peso_actual: Calcula el peso total actual del estante
        espacio_disponible: Calcula el espacio disponible en kg
        __str__: Retorna representación en string del estante
    """
    
    def __init__(self, id_estante: str, capacidad_max_kg: float = 8.0):
        """
        Inicializa un nuevo estante.
        
        Parámetros:
            id_estante (str): Identificador único del estante
            capacidad_max_kg (float, opcional): Capacidad máxima en kg. Default: 8.0
        """
        self.id_estante = id_estante.strip()
        self.capacidad_max_kg = capacidad_max_kg
        self.libros_asignados = []  # Lista de objetos Libro
    
    def agregar_libro(self, libro) -> bool:
        """
        Agrega un libro al estante si hay capacidad disponible.
        
        Parámetros:
            libro: Objeto Libro a agregar
            
        Retorna:
            bool: True si se agregó exitosamente, False si no hay capacidad
        """
        peso_actual = self.peso_actual()
        if peso_actual + libro.peso_kg <= self.capacidad_max_kg:
            self.libros_asignados.append(libro)
            return True
        return False
    
    def remover_libro(self, isbn: str) -> bool:
        """
        Remueve un libro del estante por ISBN.
        
        Parámetros:
            isbn (str): ISBN del libro a remover
            
        Retorna:
            bool: True si se removió exitosamente, False si no se encontró
        """
        for i, libro in enumerate(self.libros_asignados):
            if libro.isbn == isbn:
                self.libros_asignados.pop(i)
                return True
        return False
    
    def peso_actual(self) -> float:
        """
        Calcula el peso total actual del estante.
        
        Retorna:
            float: Peso total en kilogramos
        """
        return sum(libro.peso_kg for libro in self.libros_asignados)
    
    def espacio_disponible(self) -> float:
        """
        Calcula el espacio disponible en kilogramos.
        
        Retorna:
            float: Espacio disponible en kg
        """
        return self.capacidad_max_kg - self.peso_actual()
    
    def __str__(self) -> str:
        """
        Retorna representación en string del estante.
        
        Retorna:
            str: String con información del estante
        """
        peso_act = self.peso_actual()
        return f"Estante {self.id_estante}: {len(self.libros_asignados)} libros, {peso_act:.2f}/{self.capacidad_max_kg} kg"






