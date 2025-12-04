# src/gestores/gestor_usuarios.py
"""
Módulo que gestiona las operaciones CRUD de usuarios.
"""

from src.models.usuario import Usuario
from src.utils.persistencia import cargar_usuarios, guardar_usuarios

class GestorUsuarios:
    """
    Gestiona todas las operaciones relacionadas con usuarios.
    Implementa operaciones CRUD: Crear, Leer, Actualizar, Eliminar.
    
    Atributos:
        usuarios (dict): Diccionario de usuarios {id_usuario: Usuario}
    
    Métodos:
        crear_usuario: Crea un nuevo usuario
        buscar_usuario: Busca un usuario por ID
        modificar_usuario: Modifica los datos de un usuario
        eliminar_usuario: Elimina un usuario
        listar_usuarios: Lista todos los usuarios
        existe_usuario: Verifica si un usuario existe
    """
    
    def __init__(self):
        """Inicializa el gestor de usuarios y carga datos persistentes."""
        self.usuarios = cargar_usuarios()
    
    def crear_usuario(self, id_usuario: str, nombre: str) -> tuple[bool, str]:
        """
        Crea un nuevo usuario.
        
        Parámetros:
            id_usuario (str): Identificador único del usuario
            nombre (str): Nombre completo del usuario
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        id_usuario = id_usuario.strip()
        nombre = nombre.strip()
        
        if not id_usuario or not nombre:
            return False, "ID y nombre son obligatorios"
        
        if id_usuario in self.usuarios:
            return False, f"El usuario con ID '{id_usuario}' ya existe"
        
        self.usuarios[id_usuario] = Usuario(id_usuario, nombre)
        guardar_usuarios(self.usuarios)
        return True, f"Usuario '{nombre}' creado exitosamente"
    
    def buscar_usuario(self, id_usuario: str) -> Usuario:
        """
        Busca un usuario por ID.
        
        Parámetros:
            id_usuario (str): ID del usuario a buscar
            
        Retorna:
            Usuario: Objeto Usuario si existe, None en caso contrario
        """
        return self.usuarios.get(id_usuario.strip())
    
    def modificar_usuario(self, id_usuario: str, nuevo_nombre: str) -> tuple[bool, str]:
        """
        Modifica el nombre de un usuario existente.
        
        Parámetros:
            id_usuario (str): ID del usuario a modificar
            nuevo_nombre (str): Nuevo nombre del usuario
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        id_usuario = id_usuario.strip()
        nuevo_nombre = nuevo_nombre.strip()
        
        if not nuevo_nombre:
            return False, "El nombre no puede estar vacío"
        
        if id_usuario not in self.usuarios:
            return False, f"Usuario con ID '{id_usuario}' no existe"
        
        self.usuarios[id_usuario].nombre = nuevo_nombre
        guardar_usuarios(self.usuarios)
        return True, f"Usuario '{id_usuario}' modificado exitosamente"
    
    def eliminar_usuario(self, id_usuario: str) -> tuple[bool, str]:
        """
        Elimina un usuario del sistema.
        
        Parámetros:
            id_usuario (str): ID del usuario a eliminar
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        id_usuario = id_usuario.strip()
        
        if id_usuario not in self.usuarios:
            return False, f"Usuario con ID '{id_usuario}' no existe"
        
        nombre = self.usuarios[id_usuario].nombre
        del self.usuarios[id_usuario]
        guardar_usuarios(self.usuarios)
        return True, f"Usuario '{nombre}' eliminado exitosamente"
    
    def listar_usuarios(self) -> list[Usuario]:
        """
        Lista todos los usuarios registrados.
        
        Retorna:
            list[Usuario]: Lista de todos los usuarios
        """
        return list(self.usuarios.values())
    
    def existe_usuario(self, id_usuario: str) -> bool:
        """
        Verifica si un usuario existe.
        
        Parámetros:
            id_usuario (str): ID del usuario a verificar
            
        Retorna:
            bool: True si existe, False en caso contrario
        """
        return id_usuario.strip() in self.usuarios






