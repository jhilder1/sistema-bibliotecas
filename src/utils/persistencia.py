# src/utils/persistencia.py
"""
Módulo de persistencia de datos.
Maneja la carga y guardado de datos en archivos CSV y JSON.
"""

import csv
import json
from src.models.libro import Libro
from src.models.pila import Pila
from src.models.cola import Cola
from src.models.usuario import Usuario
from src.models.estante import Estante

DATA_PATH = "data"

def cargar_libros_csv(ruta: str) -> list[Libro]:
    """
    Carga libros desde un archivo CSV.
    
    Parámetros:
        ruta (str): Ruta al archivo CSV con los libros
        
    Retorna:
        list[Libro]: Lista de objetos Libro cargados desde el CSV
    """
    libros = []
    with open(ruta, newline='', encoding='utf-8') as f:
        lector = csv.DictReader(f)
        for fila in lector:
            libro = Libro(
                isbn=fila['ISBN'],
                titulo=fila['Titulo'],
                autor=fila['Autor'],
                peso_kg=float(fila['Peso_kg'].replace(',', '.')),
                valor_cop=int(fila['Valor_COP']),
                categoria=fila.get('Categoria', ''),
                stock=int(fila.get('Stock', 1))
            )
            libros.append(libro)
    return libros

def guardar_libros_csv(lista_libros: list[Libro], ruta: str = f"{DATA_PATH}/libros_iniciales.csv"):
    """
    Guarda una lista de libros en un archivo CSV.
    Sobrescribe el archivo completo con todos los libros del inventario.
    
    Parámetros:
        lista_libros (list[Libro]): Lista de objetos Libro a guardar
        ruta (str, opcional): Ruta al archivo CSV. Default: data/libros_iniciales.csv
    """
    try:
        with open(ruta, 'w', newline='', encoding='utf-8') as f:
            escritor = csv.writer(f)
            # Escribir encabezados
            escritor.writerow(['ISBN', 'Titulo', 'Autor', 'Peso_kg', 'Valor_COP', 'Categoria', 'Stock'])
            # Escribir cada libro
            for libro in lista_libros:
                escritor.writerow([
                    libro.isbn,
                    libro.titulo,
                    libro.autor,
                    libro.peso_kg,
                    libro.valor_cop,
                    libro.categoria,
                    libro.stock
                ])
    except Exception as e:
        print(f"Error al guardar libros en CSV: {str(e)}")

def cargar_historial() -> dict:
    """
    Carga el historial de préstamos desde el archivo JSON.
    
    Retorna:
        dict: Diccionario {id_usuario: Pila()} con el historial de préstamos
    """
    try:
        with open(f"{DATA_PATH}/historial_prestamos.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            resultado = {}
            for user_id, prestamos in data.items():
                pila = Pila()
                for p in prestamos:
                    pila.push(p)
                resultado[user_id] = pila
            return resultado
    except:
        return {}

def guardar_historial(historial: dict):
    """
    Guarda el historial de préstamos en el archivo JSON.
    
    Parámetros:
        historial (dict): Diccionario {id_usuario: Pila()} con el historial
    """
    data = {k: v.to_list() for k, v in historial.items()}
    with open(f"{DATA_PATH}/historial_prestamos.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def cargar_reservas() -> dict:
    """
    Carga las reservas pendientes desde el archivo JSON.
    
    Retorna:
        dict: Diccionario {isbn: Cola()} con las reservas pendientes
    """
    try:
        with open(f"{DATA_PATH}/reservas_pendientes.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            resultado = {}
            for isbn, usuarios in data.items():
                cola = Cola()
                for u in usuarios:
                    cola.encolar(u)
                resultado[isbn] = cola
            return resultado
    except:
        return {}

def guardar_reservas(reservas: dict):
    """
    Guarda las reservas pendientes en el archivo JSON.
    
    Parámetros:
        reservas (dict): Diccionario {isbn: Cola()} con las reservas
    """
    data = {k: v.to_list() for k, v in reservas.items()}
    with open(f"{DATA_PATH}/reservas_pendientes.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def cargar_usuarios() -> dict:
    """
    Carga los usuarios desde el archivo JSON.
    
    Retorna:
        dict: Diccionario de usuarios {id_usuario: Usuario}
    """
    try:
        with open(f"{DATA_PATH}/usuarios.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            resultado = {}
            for user_id, user_data in data.items():
                resultado[user_id] = Usuario(user_data['id_usuario'], user_data['nombre'])
            return resultado
    except:
        return {}

def guardar_usuarios(usuarios: dict):
    """
    Guarda los usuarios en el archivo JSON.
    
    Parámetros:
        usuarios (dict): Diccionario de usuarios {id_usuario: Usuario}
    """
    data = {}
    for user_id, usuario in usuarios.items():
        data[user_id] = {
            'id_usuario': usuario.id_usuario,
            'nombre': usuario.nombre
        }
    with open(f"{DATA_PATH}/usuarios.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def cargar_estantes() -> dict:
    """
    Carga los estantes desde el archivo JSON.
    Nota: Los libros asignados se cargan por referencia desde el inventario.
    
    Retorna:
        dict: Diccionario de estantes {id_estante: Estante}
    """
    try:
        with open(f"{DATA_PATH}/estantes.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            resultado = {}
            for estante_id, estante_data in data.items():
                estante = Estante(estante_data['id_estante'], estante_data['capacidad_max_kg'])
                # Los libros se asignarán después desde el inventario
                resultado[estante_id] = estante
            return resultado
    except:
        return {}

def guardar_estantes(estantes: dict):
    """
    Guarda los estantes en el archivo JSON.
    Solo guarda los IDs de los libros asignados.
    
    Parámetros:
        estantes (dict): Diccionario de estantes {id_estante: Estante}
    """
    data = {}
    for estante_id, estante in estantes.items():
        data[estante_id] = {
            'id_estante': estante.id_estante,
            'capacidad_max_kg': estante.capacidad_max_kg,
            'libros_isbn': [libro.isbn for libro in estante.libros_asignados]
        }
    with open(f"{DATA_PATH}/estantes.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

