# src/algoritmos/ordenamiento.py
"""
Módulo que implementa algoritmos de ordenamiento.
Incluye ordenamiento por inserción y merge sort.
"""

def insercion_ordenar(lista_libros):
    """
    Ordena in-place una lista de libros por ISBN usando el algoritmo de inserción.
    Complejidad: O(n²) en el peor caso, O(n) en el mejor caso (lista ordenada).
    Mantiene el Inventario Ordenado siempre actualizado.
    
    Parámetros:
        lista_libros (list): Lista de objetos Libro a ordenar (se modifica in-place)
    """
    for i in range(1, len(lista_libros)):
        actual = lista_libros[i]
        j = i - 1
        while j >= 0 and lista_libros[j].isbn > actual.isbn:
            lista_libros[j + 1] = lista_libros[j]
            j -= 1
        lista_libros[j + 1] = actual

def merge_sort_por_valor(libros):
    """
    Ordena una lista de libros por valor (COP) en orden descendente usando Merge Sort.
    Complejidad: O(n log n) en todos los casos.
    Retorna una NUEVA lista ordenada sin modificar la original.
    
    Parámetros:
        libros (list): Lista de objetos Libro a ordenar
        
    Retorna:
        list: Nueva lista ordenada por valor descendente
    """
    if len(libros) <= 1:
        return libros.copy()

    medio = len(libros) // 2
    izquierda = merge_sort_por_valor(libros[:medio])
    derecha = merge_sort_por_valor(libros[medio:])

    return merge(izquierda, derecha)

def merge(izq, der):
    """
    Función auxiliar para Merge Sort.
    Combina dos listas ordenadas en una sola lista ordenada.
    
    Parámetros:
        izq (list): Lista izquierda ordenada
        der (list): Lista derecha ordenada
        
    Retorna:
        list: Lista combinada y ordenada
    """
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if izq[i].valor_cop > der[j].valor_cop:  # Mayor valor primero
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    return resultado