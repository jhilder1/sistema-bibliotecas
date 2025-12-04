# src/gestores/gestor_estantes.py
"""
Módulo que gestiona las operaciones CRUD de estantes.
"""

from src.models.estante import Estante
from src.utils.persistencia import cargar_estantes, guardar_estantes
from src.estructuras.inventario import GestorInventario

class GestorEstantes:
    """
    Gestiona todas las operaciones relacionadas con estantes.
    Implementa operaciones CRUD: Crear, Leer, Actualizar, Eliminar.
    
    Atributos:
        estantes (dict): Diccionario de estantes {id_estante: Estante}
        inventario (GestorInventario): Referencia al inventario para asignar libros
    
    Métodos:
        crear_estante: Crea un nuevo estante
        buscar_estante: Busca un estante por ID
        modificar_estante: Modifica la capacidad de un estante
        eliminar_estante: Elimina un estante
        listar_estantes: Lista todos los estantes
        asignar_libro: Asigna un libro a un estante
        remover_libro: Remueve un libro de un estante
    """
    
    def __init__(self, inventario: GestorInventario):
        """
        Inicializa el gestor de estantes.
        
        Parámetros:
            inventario (GestorInventario): Gestor del inventario de libros
        """
        self.inventario = inventario
        self.estantes = cargar_estantes()
        # No restaurar libros aquí porque el inventario puede estar vacío
        # Se debe llamar restaurar_libros_estantes() después de cargar los libros
    
    def restaurar_libros_estantes(self):
        """
        Restaura las referencias de libros en los estantes desde el inventario.
        Debe llamarse después de que el inventario haya sido cargado con los libros.
        """
        try:
            with open("data/estantes.json", "r", encoding="utf-8") as f:
                import json
                data = json.load(f)
                for estante_id, estante_data in data.items():
                    if estante_id in self.estantes:
                        estante = self.estantes[estante_id]
                        estante.libros_asignados = []
                        for isbn in estante_data.get('libros_isbn', []):
                            # Asegurar que isbn sea string
                            isbn_str = str(isbn).strip()
                            encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn_str)
                            if encontrado:
                                estante.libros_asignados.append(libro)
                            else:
                                # Si no se encuentra, intentar buscar en la lista general como fallback
                                for libro_gen in self.inventario.general:
                                    if str(libro_gen.isbn).strip() == isbn_str:
                                        estante.libros_asignados.append(libro_gen)
                                        break
        except Exception as e:
            # Log del error para debugging
            print(f"Error al restaurar libros de estantes: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def crear_estante(self, id_estante: str, capacidad_max_kg: float = 8.0) -> tuple[bool, str]:
        """
        Crea un nuevo estante.
        
        Parámetros:
            id_estante (str): Identificador único del estante
            capacidad_max_kg (float, opcional): Capacidad máxima en kg. Default: 8.0
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        id_estante = id_estante.strip()
        
        if not id_estante:
            return False, "ID del estante es obligatorio"
        
        if id_estante in self.estantes:
            return False, f"El estante con ID '{id_estante}' ya existe"
        
        if capacidad_max_kg <= 0:
            return False, "La capacidad debe ser mayor a 0"
        
        self.estantes[id_estante] = Estante(id_estante, capacidad_max_kg)
        guardar_estantes(self.estantes)
        return True, f"Estante '{id_estante}' creado exitosamente"
    
    def buscar_estante(self, id_estante: str) -> Estante:
        """
        Busca un estante por ID.
        
        Parámetros:
            id_estante (str): ID del estante a buscar
            
        Retorna:
            Estante: Objeto Estante si existe, None en caso contrario
        """
        return self.estantes.get(id_estante.strip())
    
    def modificar_estante(self, id_estante: str, nueva_capacidad: float) -> tuple[bool, str]:
        """
        Modifica la capacidad máxima de un estante.
        
        Parámetros:
            id_estante (str): ID del estante a modificar
            nueva_capacidad (float): Nueva capacidad máxima en kg
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        id_estante = id_estante.strip()
        
        if id_estante not in self.estantes:
            return False, f"Estante con ID '{id_estante}' no existe"
        
        if nueva_capacidad <= 0:
            return False, "La capacidad debe ser mayor a 0"
        
        estante = self.estantes[id_estante]
        peso_actual = estante.peso_actual()
        
        if nueva_capacidad < peso_actual:
            return False, f"La nueva capacidad ({nueva_capacidad} kg) es menor al peso actual ({peso_actual:.2f} kg)"
        
        estante.capacidad_max_kg = nueva_capacidad
        guardar_estantes(self.estantes)
        return True, f"Estante '{id_estante}' modificado exitosamente"
    
    def eliminar_estante(self, id_estante: str) -> tuple[bool, str]:
        """
        Elimina un estante del sistema.
        
        Parámetros:
            id_estante (str): ID del estante a eliminar
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        id_estante = id_estante.strip()
        
        if id_estante not in self.estantes:
            return False, f"Estante con ID '{id_estante}' no existe"
        
        del self.estantes[id_estante]
        guardar_estantes(self.estantes)
        return True, f"Estante '{id_estante}' eliminado exitosamente"
    
    def listar_estantes(self) -> list[Estante]:
        """
        Lista todos los estantes registrados.
        
        Retorna:
            list[Estante]: Lista de todos los estantes
        """
        return list(self.estantes.values())
    
    def asignar_libro(self, id_estante: str, isbn: str) -> tuple[bool, str]:
        """
        Asigna un libro a un estante.
        
        Parámetros:
            id_estante (str): ID del estante
            isbn (str): ISBN del libro a asignar
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        estante = self.buscar_estante(id_estante)
        if not estante:
            return False, f"Estante '{id_estante}' no existe"
        
        encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if not encontrado:
            return False, f"Libro con ISBN '{isbn}' no existe"
        
        # Verificar si el libro ya está asignado a algún estante
        for est in self.estantes.values():
            if any(lib.isbn == isbn for lib in est.libros_asignados):
                return False, f"El libro ya está asignado al estante '{est.id_estante}'"
        
        if estante.agregar_libro(libro):
            guardar_estantes(self.estantes)
            return True, f"Libro '{libro.titulo}' asignado al estante '{id_estante}'"
        else:
            espacio = estante.espacio_disponible()
            return False, f"No hay capacidad. Espacio disponible: {espacio:.2f} kg, necesario: {libro.peso_kg} kg"
    
    def remover_libro(self, id_estante: str, isbn: str) -> tuple[bool, str]:
        """
        Remueve un libro de un estante.
        
        Parámetros:
            id_estante (str): ID del estante
            isbn (str): ISBN del libro a remover
            
        Retorna:
            tuple[bool, str]: (True, mensaje_exito) o (False, mensaje_error)
        """
        estante = self.buscar_estante(id_estante)
        if not estante:
            return False, f"Estante '{id_estante}' no existe"
        
        if estante.remover_libro(isbn):
            guardar_estantes(self.estantes)
            return True, f"Libro removido del estante '{id_estante}'"
        else:
            return False, f"El libro no está asignado al estante '{id_estante}'"




