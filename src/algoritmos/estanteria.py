# src/algoritmos/estanteria.py
"""
Módulo que implementa algoritmos para resolver problemas de asignación de estantes.
Incluye fuerza bruta y backtracking para optimización.
"""

from src.models.libro import Libro
from itertools import combinations

def fuerza_bruta_riesgo(lista_libros: list[Libro]) -> list[tuple[Libro, Libro, Libro, Libro]]:
    """
    Algoritmo de fuerza bruta que encuentra todas las combinaciones de exactamente 4 libros
    que superen 8 kg en peso total (umbral de riesgo para un estante).
    Complejidad: O(C(n,4)) = O(n⁴) donde n es el número de libros.
    
    Parámetros:
        lista_libros (list[Libro]): Lista de libros disponibles
        
    Retorna:
        list[tuple]: Lista de tuplas con combinaciones de 4 libros que superan 8 kg
    """
    combinaciones_riesgo = []
    
    # Generar todas las combinaciones de exactamente 4 libros
    for combo in combinations(lista_libros, 4):
        peso_total = sum(libro.peso_kg for libro in combo)
        if peso_total > 8.0:
            combinaciones_riesgo.append(combo)
    
    return combinaciones_riesgo

def backtracking_estanteria_optima(lista_libros: list[Libro], peso_maximo: float = 8.0) -> tuple[list[Libro], float, int]:
    """
    Algoritmo de backtracking que resuelve el problema de la mochila 0/1.
    Encuentra la combinación de libros que maximiza el valor total sin superar el peso máximo.
    Complejidad: O(2ⁿ) en el peor caso, optimizado con poda.
    
    Parámetros:
        lista_libros (list[Libro]): Lista de libros disponibles
        peso_maximo (float, opcional): Peso máximo permitido. Default: 8.0 kg
        
    Retorna:
        tuple[list[Libro], float, int]: 
            - Lista de libros en la mejor combinación
            - Valor total en pesos colombianos
            - Peso total en kilogramos
    """
    mejor_combinacion = []
    mejor_valor = 0
    mejor_peso = 0.0
    
    def backtrack(indice: int, combinacion_actual: list[Libro], peso_actual: float, valor_actual: int):
        """
        Función recursiva de backtracking.
        Explora todas las combinaciones posibles de libros.
        """
        nonlocal mejor_combinacion, mejor_valor, mejor_peso
        
        # Caso base: hemos procesado todos los libros
        if indice >= len(lista_libros):
            if valor_actual > mejor_valor:
                mejor_combinacion = combinacion_actual.copy()
                mejor_valor = valor_actual
                mejor_peso = peso_actual
            return
        
        libro_actual = lista_libros[indice]
        
        # Opción 1: No incluir el libro actual
        backtrack(indice + 1, combinacion_actual, peso_actual, valor_actual)
        
        # Opción 2: Incluir el libro actual (si cabe)
        if peso_actual + libro_actual.peso_kg <= peso_maximo:
            combinacion_actual.append(libro_actual)
            backtrack(
                indice + 1,
                combinacion_actual,
                peso_actual + libro_actual.peso_kg,
                valor_actual + libro_actual.valor_cop
            )
            combinacion_actual.pop()  # Backtrack: remover el libro agregado
    
    backtrack(0, [], 0.0, 0)
    return mejor_combinacion, mejor_valor, mejor_peso

