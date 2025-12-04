# src/gestores/gestor_prestamos.py
"""
Módulo que gestiona las operaciones de préstamos y reservas.
"""

import json
from datetime import datetime
from src.models.pila import Pila
from src.models.cola import Cola
from src.utils.persistencia import cargar_historial, guardar_historial, cargar_reservas, guardar_reservas, guardar_libros_csv

class GestorPrestamos:
    """
    Gestiona todas las operaciones relacionadas con préstamos y reservas.
    Utiliza Pilas (LIFO) para historial de préstamos y Colas (FIFO) para reservas.
    
    Atributos:
        inventario: Referencia al gestor de inventario
        historial_usuarios (dict): Diccionario {id_usuario: Pila()} con historial de préstamos
        reservas_libros (dict): Diccionario {isbn: Cola()} con lista de espera por libro
    
    Métodos:
        prestar_libro: Realiza un préstamo de libro
        devolver_libro: Procesa la devolución de un libro
        reservar_libro: Crea una reserva para un libro agotado
        consultar_historial_usuario: Consulta el historial de préstamos de un usuario
        listar_reservas: Lista todas las reservas pendientes
        listar_reservas_libro: Lista las reservas de un libro específico
    """
    def __init__(self, inventario):
        self.inventario = inventario
        self.historial_usuarios = {}   # {id_usuario: Pila()}
        self.reservas_libros = {}      # {isbn: Cola()}
        self.cargar_datos_persistentes()

    def cargar_datos_persistentes(self):
        self.historial_usuarios = cargar_historial()
        self.reservas_libros = cargar_reservas()

    def prestar_libro(self, isbn: str, id_usuario: str) -> str:
        encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if not encontrado:
            return "Libro no existe"
        if libro.stock <= 0:
            return "Sin stock disponible"

        libro.stock -= 1
        prestamo = {"isbn": isbn, "fecha": datetime.now().strftime("%Y-%m-%d")}
        
        if id_usuario not in self.historial_usuarios:
            self.historial_usuarios[id_usuario] = Pila()
        self.historial_usuarios[id_usuario].push(prestamo)

        guardar_historial(self.historial_usuarios)
        # Guardar libros en CSV para actualizar el stock
        guardar_libros_csv(self.inventario.general)
        return f"Préstamo exitoso: {libro.titulo}"

    def devolver_libro(self, isbn: str, id_usuario: str) -> str:
        # Asegurar que isbn sea string
        isbn = str(isbn).strip()
        id_usuario = str(id_usuario).strip()
        
        # Verificar que el libro existe
        encontrado, idx, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if not encontrado:
            return "Libro no existe"

        # Eliminar el préstamo del historial del usuario (LIFO - último en entrar, primero en salir)
        prestamo_eliminado = False
        if id_usuario in self.historial_usuarios and not self.historial_usuarios[id_usuario].esta_vacia():
            # Buscar y eliminar el préstamo del historial
            historial_lista = self.historial_usuarios[id_usuario].to_list()
            nueva_pila = Pila()
            
            # Reconstruir la pila sin el préstamo que se está devolviendo
            for prestamo in reversed(historial_lista):
                if prestamo.get('isbn', '') != isbn or prestamo_eliminado:
                    nueva_pila.push(prestamo)
                else:
                    prestamo_eliminado = True
            
            self.historial_usuarios[id_usuario] = nueva_pila

        libro.stock += 1

        # CRÍTICO: si hay reservas, asignar al primero en la cola
        if isbn in self.reservas_libros and not self.reservas_libros[isbn].esta_vacia():
            usuario_reserva = self.reservas_libros[isbn].desencolar()
            libro.stock -= 1  # se lo prestamos automáticamente
            prestamo = {"isbn": isbn, "fecha": datetime.now().strftime("%Y-%m-%d")}
            if usuario_reserva not in self.historial_usuarios:
                self.historial_usuarios[usuario_reserva] = Pila()
            self.historial_usuarios[usuario_reserva].push(prestamo)
            guardar_historial(self.historial_usuarios)
            guardar_reservas(self.reservas_libros)
            # Guardar libros en CSV para actualizar el stock
            guardar_libros_csv(self.inventario.general)
            return f"Libro devuelto y asignado automáticamente a usuario en reserva: {usuario_reserva}"
        
        guardar_historial(self.historial_usuarios)
        guardar_reservas(self.reservas_libros)
        # Guardar libros en CSV para actualizar el stock
        guardar_libros_csv(self.inventario.general)
        return "Devolución exitosa"

    def reservar_libro(self, isbn: str, id_usuario: str) -> str:
        encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if not encontrado:
            return "Libro no existe"
        if libro.stock > 0:
            return "El libro tiene stock, no se puede reservar"

        if isbn not in self.reservas_libros:
            self.reservas_libros[isbn] = Cola()
        self.reservas_libros[isbn].encolar(id_usuario)
        guardar_reservas(self.reservas_libros)
        return f"Reserva realizada. Posición en cola: {len(self.reservas_libros[isbn])}"
    
    def consultar_historial_usuario(self, id_usuario: str) -> list:
        """
        Consulta el historial completo de préstamos de un usuario.
        
        Parámetros:
            id_usuario (str): ID del usuario
            
        Retorna:
            list: Lista de préstamos (diccionarios con isbn y fecha)
        """
        if id_usuario not in self.historial_usuarios:
            return []
        return self.historial_usuarios[id_usuario].to_list()
    
    def listar_reservas(self) -> dict:
        """
        Lista todas las reservas pendientes organizadas por libro.
        
        Retorna:
            dict: Diccionario {isbn: [lista de usuarios en cola]}
        """
        resultado = {}
        for isbn, cola in self.reservas_libros.items():
            if not cola.esta_vacia():
                resultado[isbn] = cola.to_list()
        return resultado
    
    def listar_reservas_libro(self, isbn: str) -> list:
        """
        Lista las reservas pendientes de un libro específico.
        
        Parámetros:
            isbn (str): ISBN del libro
            
        Retorna:
            list: Lista de IDs de usuarios en la cola de espera
        """
        if isbn not in self.reservas_libros:
            return []
        return self.reservas_libros[isbn].to_list()