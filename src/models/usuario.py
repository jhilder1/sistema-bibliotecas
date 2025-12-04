# src/models/usuario.py
"""
Módulo que define la clase Usuario para representar un usuario de la biblioteca.
"""

class Usuario:
    """
    Representa un usuario de la biblioteca.
    
    Atributos:
        id_usuario (str): Identificador único del usuario
        nombre (str): Nombre completo del usuario
    
    Métodos:
        __init__: Inicializa un nuevo usuario
        __str__: Retorna representación en string del usuario
    """
    
    def __init__(self, id_usuario: str, nombre: str):
        """
        Inicializa un nuevo usuario.
        
        Parámetros:
            id_usuario (str): Identificador único del usuario
            nombre (str): Nombre completo del usuario
        """
        self.id_usuario = id_usuario.strip()
        self.nombre = nombre.strip()

    def __str__(self) -> str:
        """
        Retorna representación en string del usuario.
        
        Retorna:
            str: String con formato "ID - Nombre"
        """
        return f"{self.id_usuario} - {self.nombre}"