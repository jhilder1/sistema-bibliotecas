# src/models/pila.py
"""
Módulo que implementa la estructura de datos Pila (LIFO - Last In First Out).
Usada para el historial de préstamos por usuario.
"""

class Pila:
    """
    Implementación de una Pila (LIFO - Last In First Out).
    El último elemento agregado es el primero en salir.
    Usada para almacenar el historial de préstamos por usuario.
    
    Atributos:
        items (list): Lista interna que almacena los elementos de la pila
    
    Métodos:
        push: Agrega un elemento al tope de la pila
        pop: Elimina y retorna el elemento del tope
        esta_vacia: Verifica si la pila está vacía
        ver_tope: Retorna el elemento del tope sin eliminarlo
        to_list: Retorna una copia de la pila como lista
    """
    
    def __init__(self):
        """Inicializa una pila vacía."""
        self.items = []

    def push(self, item):
        """
        Agrega un elemento al tope de la pila (LIFO).
        
        Parámetros:
            item: Elemento a agregar (puede ser dict, Libro, o cualquier objeto)
        """
        self.items.append(item)

    def pop(self):
        """
        Elimina y retorna el elemento del tope de la pila.
        
        Retorna:
            El elemento del tope, o None si la pila está vacía
        """
        if not self.esta_vacia():
            return self.items.pop()
        return None

    def esta_vacia(self) -> bool:
        """
        Verifica si la pila está vacía.
        
        Retorna:
            bool: True si la pila está vacía, False en caso contrario
        """
        return len(self.items) == 0

    def ver_tope(self):
        """
        Retorna el elemento del tope sin eliminarlo.
        
        Retorna:
            El elemento del tope, o None si la pila está vacía
        """
        return self.items[-1] if self.items else None

    def __len__(self) -> int:
        """
        Retorna el número de elementos en la pila.
        
        Retorna:
            int: Cantidad de elementos
        """
        return len(self.items)

    def to_list(self) -> list:
        """
        Retorna una copia de la pila como lista.
        Útil para persistencia en archivos JSON.
        
        Retorna:
            list: Copia de los elementos de la pila
        """
        return self.items.copy()