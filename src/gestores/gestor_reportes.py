# src/gestores/gestor_reportes.py
"""
Módulo que gestiona los reportes y análisis del sistema.
Incluye funciones recursivas que utilizan Pilas y Colas.
"""

from src.models.libro import Libro
from src.models.pila import Pila
from src.models.cola import Cola
from src.algoritmos.ordenamiento import merge_sort_por_valor

class GestorReportes:
    """
    Gestiona los reportes y análisis del sistema de biblioteca.
    Implementa funciones recursivas usando Pilas y Colas.
    
    Atributos:
        inventario: Referencia al gestor de inventario
    
    Métodos:
        reporte_global_ordenado_valor: Genera reporte ordenado por valor usando Merge Sort
        valor_total_autor_recursion_pila: Calcula valor total usando recursión de pila
        peso_promedio_autor_recursion_cola: Calcula peso promedio usando recursión de cola
    """
    def __init__(self, inventario):
        self.inventario = inventario
    
    def reporte_global_ordenado_valor(self) -> list[Libro]:
        """
        Reporte global ordenado por valor descendente usando Merge Sort.
        Retorna nueva lista ordenada.
        
        Retorna:
            list[Libro]: Lista de libros ordenada por valor (descendente)
        """
        todos_libros = self.inventario.general.copy()
        return merge_sort_por_valor(todos_libros)
    
    def guardar_reporte_global_archivo(self, ruta: str = "data/reporte_global_ordenado.txt") -> bool:
        """
        Genera y guarda el reporte global ordenado por valor en un archivo de texto.
        Usa Merge Sort para ordenar los libros por valor.
        
        Parámetros:
            ruta (str, opcional): Ruta del archivo donde guardar el reporte. 
                                 Default: data/reporte_global_ordenado.txt
        
        Retorna:
            bool: True si se guardó exitosamente, False en caso contrario
        """
        try:
            libros_ordenados = self.reporte_global_ordenado_valor()
            
            with open(ruta, 'w', encoding='utf-8') as f:
                f.write("="*80 + "\n")
                f.write("REPORTE GLOBAL DE INVENTARIO\n")
                f.write("Ordenado por Valor (COP) - Algoritmo: Merge Sort\n")
                f.write("="*80 + "\n\n")
                f.write(f"Total de libros: {len(libros_ordenados)}\n")
                f.write(f"Fecha de generación: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("-"*80 + "\n\n")
                
                if libros_ordenados:
                    for i, libro in enumerate(libros_ordenados, 1):
                        f.write(f"{i}. {libro.titulo}\n")
                        f.write(f"   ISBN: {libro.isbn}\n")
                        f.write(f"   Autor: {libro.autor}\n")
                        f.write(f"   Valor: ${libro.valor_cop:,} COP\n")
                        f.write(f"   Peso: {libro.peso_kg} kg\n")
                        f.write(f"   Stock: {libro.stock}\n")
                        f.write(f"   Categoría: {libro.categoria}\n")
                        f.write("\n" + "-"*80 + "\n\n")
                else:
                    f.write("No hay libros en el inventario.\n")
            
            return True
        except Exception as e:
            print(f"Error al guardar reporte global: {str(e)}")
            return False
    
    def valor_total_autor_recursion_pila(self, autor: str, pila: Pila = None, valor_acumulado: int = 0) -> int:
        """
        Recursión de PILA: calcula el valor total de libros de un autor.
        Usa recursión simulando una pila (LIFO).
        """
        if pila is None:
            # Inicializar: crear pila con todos los libros del autor
            pila = Pila()
            for libro in self.inventario.general:
                if autor.lower() in libro.autor.lower():
                    pila.push(libro)
        
        # Caso base: pila vacía
        if pila.esta_vacia():
            return valor_acumulado
        
        # Procesar tope de la pila (LIFO)
        libro = pila.pop()
        nuevo_valor = valor_acumulado + libro.valor_cop
        
        # Llamada recursiva
        return self.valor_total_autor_recursion_pila(autor, pila, nuevo_valor)
    
    def peso_promedio_autor_recursion_cola(self, autor: str, cola: Cola = None, peso_acumulado: float = 0.0, cantidad: int = 0, nivel: int = 0) -> float:
        """
        Recursión de COLA: calcula el peso promedio de libros de un autor.
        Usa recursión simulando una cola (FIFO) e imprime trazas por consola.
        """
        if cola is None:
            # Inicializar: crear cola con todos los libros del autor
            cola = Cola()
            for libro in self.inventario.general:
                if autor.lower() in libro.autor.lower():
                    cola.encolar(libro)
            print(f"[COLA] Iniciando recursión para autor: {autor}")
            print(f"[COLA] Nivel {nivel}: Cola inicializada con {len(cola)} libros")
        
        # Caso base: cola vacía
        if cola.esta_vacia():
            promedio = peso_acumulado / cantidad if cantidad > 0 else 0.0
            print(f"[COLA] Nivel {nivel}: Cola vacía. Peso acumulado: {peso_acumulado:.2f} kg, Cantidad: {cantidad}")
            print(f"[COLA] Nivel {nivel}: Peso promedio calculado: {promedio:.2f} kg")
            return promedio
        
        # Procesar frente de la cola (FIFO)
        libro = cola.desencolar()
        nuevo_peso = peso_acumulado + libro.peso_kg
        nueva_cantidad = cantidad + 1
        
        print(f"[COLA] Nivel {nivel}: Procesando '{libro.titulo}' - Peso: {libro.peso_kg:.2f} kg")
        print(f"[COLA] Nivel {nivel}: Peso acumulado: {nuevo_peso:.2f} kg, Cantidad: {nueva_cantidad}")
        
        # Llamada recursiva
        resultado = self.peso_promedio_autor_recursion_cola(autor, cola, nuevo_peso, nueva_cantidad, nivel + 1)
        
        print(f"[COLA] Nivel {nivel}: Retornando desde recursión - Resultado: {resultado:.2f} kg")
        return resultado
    
    def obtener_libros_por_autor(self, autor: str) -> list[Libro]:
        """Helper: obtiene lista de libros de un autor"""
        return [libro for libro in self.inventario.general if autor.lower() in libro.autor.lower()]

