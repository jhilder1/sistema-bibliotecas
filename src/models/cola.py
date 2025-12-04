# src/models/cola.py
"""
Módulo que implementa la estructura de datos Cola (FIFO - First In First Out).
Usada para la lista de espera de reservas por libro.
"""

class Cola:
    """
    Implementación de una Cola (FIFO - First In First Out).
    El primer elemento agregado es el primero en salir.
    Usada para almacenar la lista de espera de reservas por libro.
    
    Atributos:
        items (list): Lista interna que almacena los elementos de la cola
    
    Métodos:
        encolar: Agrega un elemento al final de la cola
        desencolar: Elimina y retorna el elemento del frente
        esta_vacia: Verifica si la cola está vacía
        frente: Retorna el elemento del frente sin eliminarlo
        to_list: Retorna una copia de la cola como lista
    """
    
    def __init__(self):
        """Inicializa una cola vacía."""
        self.items = []

    def encolar(self, item):
        """
        Agrega un elemento al final de la cola (FIFO).
        
        Parámetros:
            item: Elemento a agregar (puede ser str, Libro, o cualquier objeto)
        """
        self.items.append(item)

    def desencolar(self):
        """
        Elimina y retorna el elemento del frente de la cola.
        
        Retorna:
            El elemento del frente, o None si la cola está vacía
        """
        if not self.esta_vacia():
            return self.items.pop(0)
        return None

    def esta_vacia(self) -> bool:
        """
        Verifica si la cola está vacía.
        
        Retorna:
            bool: True si la cola está vacía, False en caso contrario
        """
        return len(self.items) == 0

    def frente(self):
        """
        Retorna el elemento del frente sin eliminarlo.
        
        Retorna:
            El elemento del frente, o None si la cola está vacía
        """
        return self.items[0] if self.items else None

    def __len__(self) -> int:
        """
        Retorna el número de elementos en la cola.
        
        Retorna:
            int: Cantidad de elementos
        """
        return len(self.items)

    def to_list(self) -> list:
        """
        Retorna una copia de la cola como lista.
        Útil para persistencia en archivos JSON.
        
        Retorna:
            list: Copia de los elementos de la cola
        """
        return self.items.copy()