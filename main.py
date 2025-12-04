# main.py
"""
Sistema de Gestión de Bibliotecas (SGB)
Archivo principal que coordina todas las funcionalidades del sistema.
"""

from src.utils.persistencia import cargar_libros_csv
from src.estructuras.inventario import GestorInventario
from src.gestores.gestor_prestamos import GestorPrestamos
from src.gestores.gestor_reportes import GestorReportes
from src.gestores.gestor_usuarios import GestorUsuarios
from src.gestores.gestor_libros import GestorLibros
from src.gestores.gestor_estantes import GestorEstantes
from src.algoritmos.estanteria import fuerza_bruta_riesgo, backtracking_estanteria_optima
from src.models.libro import Libro
from src.models.usuario import Usuario
from src.models.estante import Estante

# Inicializar gestores
inventario = GestorInventario()
gestor_prestamos = GestorPrestamos(inventario)
reportes = GestorReportes(inventario)
gestor_usuarios = GestorUsuarios()
gestor_libros = GestorLibros(inventario)
gestor_estantes = GestorEstantes(inventario)

# Cargar datos iniciales
libros = cargar_libros_csv("data/libros_iniciales.csv")
for libro in libros:
    inventario.agregar_libro(libro)

# Funciones auxiliares de visualización
def listar_libros_compacto(lista_libros: list[Libro]) -> None:
    """Lista los libros de forma compacta para selección rápida"""
    if not lista_libros:
        print("No hay libros disponibles")
        return
    
    print("\n" + "="*70)
    print(f"{'#':<4} {'Título':<40} {'Autor':<20} {'Stock':<6}")
    print("="*70)
    for i, libro in enumerate(lista_libros, 1):
        stock_display = f"{libro.stock} ✓" if libro.stock > 0 else "0 ✗"
        titulo_corto = libro.titulo[:38] if len(libro.titulo) <= 38 else libro.titulo[:35] + "..."
        autor_corto = libro.autor[:18] if len(libro.autor) <= 18 else libro.autor[:15] + "..."
        print(f"{i:<4} {titulo_corto:<40} {autor_corto:<20} {stock_display:<6}")
    print("="*70)

def listar_libros_completo(lista_libros: list[Libro], mostrar_stock: bool = True) -> None:
    """Lista los libros con toda la información detallada"""
    if not lista_libros:
        print("No hay libros disponibles")
        return
    
    print("\n" + "="*95)
    print(f"{'#':<4} {'ISBN':<18} {'Título':<35} {'Autor':<20} {'Stock':<8} {'Valor':<12} {'Peso':<8}")
    print("="*95)
    for i, libro in enumerate(lista_libros, 1):
        stock_info = f"Stock: {libro.stock}" if mostrar_stock else "N/A"
        titulo_corto = libro.titulo[:33] if len(libro.titulo) <= 33 else libro.titulo[:30] + "..."
        autor_corto = libro.autor[:18] if len(libro.autor) <= 18 else libro.autor[:15] + "..."
        print(f"{i:<4} {libro.isbn:<18} {titulo_corto:<35} {autor_corto:<20} {stock_info:<8} ${libro.valor_cop:,} {libro.peso_kg}kg")
    print("="*95)

def seleccionar_libro(lista_libros: list[Libro], mensaje: str = "Seleccione un libro (número) o 0 para cancelar: ") -> Libro:
    """Permite seleccionar un libro de la lista por número"""
    if not lista_libros:
        print("No hay libros disponibles para seleccionar")
        return None
    
    while True:
        try:
            seleccion = input(mensaje).strip()
            if seleccion == "0":
                return None
            
            num = int(seleccion)
            if 1 <= num <= len(lista_libros):
                return lista_libros[num - 1]
            else:
                print(f"Por favor, ingrese un número entre 1 y {len(lista_libros)}")
        except ValueError:
            print("Por favor, ingrese un número válido")
        except KeyboardInterrupt:
            print("\nOperación cancelada")
            return None

def seleccionar_usuario(lista_usuarios: list[Usuario], mensaje: str = "Seleccione un usuario (número) o 0 para cancelar: ") -> Usuario:
    """Permite seleccionar un usuario de la lista por número"""
    if not lista_usuarios:
        print("No hay usuarios disponibles para seleccionar")
        return None
    
    print("\n" + "="*50)
    print(f"{'#':<4} {'ID Usuario':<20} {'Nombre':<25}")
    print("="*50)
    for i, usuario in enumerate(lista_usuarios, 1):
        print(f"{i:<4} {usuario.id_usuario:<20} {usuario.nombre[:23]:<25}")
    print("="*50)
    
    while True:
        try:
            seleccion = input(mensaje).strip()
            if seleccion == "0":
                return None
            
            num = int(seleccion)
            if 1 <= num <= len(lista_usuarios):
                return lista_usuarios[num - 1]
            else:
                print(f"Por favor, ingrese un número entre 1 y {len(lista_usuarios)}")
        except ValueError:
            print("Por favor, ingrese un número válido")
        except KeyboardInterrupt:
            print("\nOperación cancelada")
            return None

def seleccionar_estante(lista_estantes: list[Estante], mensaje: str = "Seleccione un estante (número) o 0 para cancelar: ") -> Estante:
    """Permite seleccionar un estante de la lista por número"""
    if not lista_estantes:
        print("No hay estantes disponibles para seleccionar")
        return None
    
    print("\n" + "="*70)
    print(f"{'#':<4} {'ID Estante':<15} {'Capacidad':<15} {'Libros':<10} {'Peso Actual':<15}")
    print("="*70)
    for i, estante in enumerate(lista_estantes, 1):
        peso_act = estante.peso_actual()
        print(f"{i:<4} {estante.id_estante:<15} {estante.capacidad_max_kg} kg{'':<8} {len(estante.libros_asignados):<10} {peso_act:.2f} kg")
    print("="*70)
    
    while True:
        try:
            seleccion = input(mensaje).strip()
            if seleccion == "0":
                return None
            
            num = int(seleccion)
            if 1 <= num <= len(lista_estantes):
                return lista_estantes[num - 1]
            else:
                print(f"Por favor, ingrese un número entre 1 y {len(lista_estantes)}")
        except ValueError:
            print("Por favor, ingrese un número válido")
        except KeyboardInterrupt:
            print("\nOperación cancelada")
            return None

# Menú principal
print("Sistema de Biblioteca Cargado - 2025")
print("="*50)

while True:
    print("\n" + "="*70)
    print(" " * 20 + "MENÚ PRINCIPAL")
    print("="*70)
    print("GESTIÓN DE PRÉSTAMOS")
    print("  1. Prestar libro")
    print("  2. Devolver libro")
    print("  3. Reservar libro")
    print("  4. Consultar historial de usuario")
    print("  5. Listar todas las reservas")
    
    print("\nGESTIÓN DE USUARIOS (CRUD)")
    print("  6. Crear usuario")
    print("  7. Buscar usuario")
    print("  8. Modificar usuario")
    print("  9. Eliminar usuario")
    print(" 10. Listar todos los usuarios")
    
    print("\nGESTIÓN DE LIBROS (CRUD)")
    print(" 11. Crear libro")
    print(" 12. Modificar libro")
    print(" 13. Eliminar libro")
    print(" 14. Buscar por título/autor")
    print(" 15. Listar todos los libros")
    
    print("\nGESTIÓN DE ESTANTES (CRUD)")
    print(" 16. Crear estante")
    print(" 17. Modificar estante")
    print(" 18. Eliminar estante")
    print(" 19. Asignar libro a estante")
    print(" 20. Remover libro de estante")
    print(" 21. Listar todos los estantes")
    
    print("\nREPORTES Y ANÁLISIS")
    print(" 22. Reporte global ordenado por valor (Merge Sort)")
    print(" 23. Valor total libros de autor (Recursión Pila)")
    print(" 24. Peso promedio libros de autor (Recursión Cola)")
    print(" 25. Fuerza bruta: combinaciones de 4 libros > 8kg")
    print(" 26. Backtracking: combinación óptima (máx valor, ≤8kg)")
    
    print("\nSALIR")
    print(" 27. Salir")
    print("="*70)
    op = input(">> ").strip()
    
    # GESTIÓN DE PRÉSTAMOS
    if op == "1":
        print("\n=== PRESTAR LIBRO ===")
        listar_libros_compacto(inventario.general)
        libro_seleccionado = seleccionar_libro(inventario.general, "\nSeleccione el libro a prestar (número) o 0 para cancelar: ")
        if libro_seleccionado:
            usuario = input("ID Usuario: ").strip()
            if usuario:
                print(gestor_prestamos.prestar_libro(libro_seleccionado.isbn, usuario))
            else:
                print("ID de usuario no válido")
    
    elif op == "2":
        print("\n=== DEVOLVER LIBRO ===")
        listar_libros_compacto(inventario.general)
        libro_seleccionado = seleccionar_libro(inventario.general, "\nSeleccione el libro a devolver (número) o 0 para cancelar: ")
        if libro_seleccionado:
            usuario = input("ID Usuario: ").strip()
            if usuario:
                print(gestor_prestamos.devolver_libro(libro_seleccionado.isbn, usuario))
            else:
                print("ID de usuario no válido")
    
    elif op == "3":
        print("\n=== RESERVAR LIBRO ===")
        listar_libros_compacto(inventario.general)
        libro_seleccionado = seleccionar_libro(inventario.general, "\nSeleccione el libro a reservar (número) o 0 para cancelar: ")
        if libro_seleccionado:
            usuario = input("ID Usuario: ").strip()
            if usuario:
                print(gestor_prestamos.reservar_libro(libro_seleccionado.isbn, usuario))
            else:
                print("ID de usuario no válido")
    
    elif op == "4":
        usuario_id = input("ID Usuario: ").strip()
        if usuario_id:
            historial = gestor_prestamos.consultar_historial_usuario(usuario_id)
            if historial:
                print(f"\n=== Historial de préstamos - Usuario: {usuario_id} ===")
                for i, prestamo in enumerate(historial, 1):
                    print(f"{i}. ISBN: {prestamo['isbn']}, Fecha: {prestamo['fecha']}")
            else:
                print("No hay préstamos registrados para este usuario")
        else:
            print("ID de usuario no válido")
    
    elif op == "5":
        print("\n=== RESERVAS PENDIENTES ===")
        reservas = gestor_prestamos.listar_reservas()
        if reservas:
            for isbn, usuarios in reservas.items():
                encontrado, _, libro = inventario.buscar_por_isbn_binaria(isbn)
                titulo = libro.titulo if encontrado else "Libro no encontrado"
                print(f"\nISBN: {isbn} - {titulo}")
                print(f"  Usuarios en cola ({len(usuarios)}):")
                for i, user_id in enumerate(usuarios, 1):
                    print(f"    {i}. {user_id}")
        else:
            print("No hay reservas pendientes")
    
    # GESTIÓN DE USUARIOS
    elif op == "6":
        print("\n=== CREAR USUARIO ===")
        id_usuario = input("ID Usuario: ").strip()
        nombre = input("Nombre completo: ").strip()
        if id_usuario and nombre:
            exito, mensaje = gestor_usuarios.crear_usuario(id_usuario, nombre)
            print(mensaje)
        else:
            print("ID y nombre son obligatorios")
    
    elif op == "7":
        print("\n=== BUSCAR USUARIO ===")
        id_usuario = input("ID Usuario: ").strip()
        if id_usuario:
            usuario = gestor_usuarios.buscar_usuario(id_usuario)
            if usuario:
                print(f"Usuario encontrado: {usuario}")
            else:
                print("Usuario no encontrado")
        else:
            print("ID de usuario no válido")
    
    elif op == "8":
        print("\n=== MODIFICAR USUARIO ===")
        usuarios = gestor_usuarios.listar_usuarios()
        usuario_seleccionado = seleccionar_usuario(usuarios, "\nSeleccione el usuario a modificar (número) o 0 para cancelar: ")
        if usuario_seleccionado:
            nuevo_nombre = input(f"Nuevo nombre (actual: {usuario_seleccionado.nombre}): ").strip()
            if nuevo_nombre:
                exito, mensaje = gestor_usuarios.modificar_usuario(usuario_seleccionado.id_usuario, nuevo_nombre)
                print(mensaje)
            else:
                print("El nombre no puede estar vacío")
    
    elif op == "9":
        print("\n=== ELIMINAR USUARIO ===")
        usuarios = gestor_usuarios.listar_usuarios()
        usuario_seleccionado = seleccionar_usuario(usuarios, "\nSeleccione el usuario a eliminar (número) o 0 para cancelar: ")
        if usuario_seleccionado:
            confirmar = input(f"¿Está seguro de eliminar a {usuario_seleccionado.nombre}? (s/n): ").strip().lower()
            if confirmar == 's':
                exito, mensaje = gestor_usuarios.eliminar_usuario(usuario_seleccionado.id_usuario)
                print(mensaje)
            else:
                print("Operación cancelada")
    
    elif op == "10":
        print("\n=== LISTADO DE USUARIOS ===")
        usuarios = gestor_usuarios.listar_usuarios()
        if usuarios:
            for i, usuario in enumerate(usuarios, 1):
                print(f"{i}. {usuario}")
        else:
            print("No hay usuarios registrados")
    
    # GESTIÓN DE LIBROS
    elif op == "11":
        print("\n=== CREAR LIBRO ===")
        try:
            isbn = input("ISBN: ").strip()
            titulo = input("Título: ").strip()
            autor = input("Autor: ").strip()
            peso_kg = float(input("Peso (kg): ").strip())
            valor_cop = int(input("Valor (COP): ").strip())
            categoria = input("Categoría (opcional): ").strip()
            stock = int(input("Stock inicial (default 1): ").strip() or "1")
            
            exito, mensaje = gestor_libros.crear_libro(isbn, titulo, autor, peso_kg, valor_cop, categoria, stock)
            print(mensaje)
        except ValueError:
            print("Error: Peso, valor y stock deben ser números válidos")
        except Exception as e:
            print(f"Error: {str(e)}")
    
    elif op == "12":
        print("\n=== MODIFICAR LIBRO ===")
        listar_libros_compacto(inventario.general)
        libro_seleccionado = seleccionar_libro(inventario.general, "\nSeleccione el libro a modificar (número) o 0 para cancelar: ")
        if libro_seleccionado:
            print("\nDeje en blanco los campos que no desea modificar:")
            titulo = input(f"Nuevo título (actual: {libro_seleccionado.titulo}): ").strip() or None
            autor = input(f"Nuevo autor (actual: {libro_seleccionado.autor}): ").strip() or None
            try:
                peso_input = input(f"Nuevo peso (actual: {libro_seleccionado.peso_kg} kg): ").strip()
                peso_kg = float(peso_input) if peso_input else None
                valor_input = input(f"Nuevo valor (actual: ${libro_seleccionado.valor_cop:,}): ").strip()
                valor_cop = int(valor_input) if valor_input else None
                categoria = input(f"Nueva categoría (actual: {libro_seleccionado.categoria}): ").strip() or None
                stock_input = input(f"Nuevo stock (actual: {libro_seleccionado.stock}): ").strip()
                stock = int(stock_input) if stock_input else None
                
                exito, mensaje = gestor_libros.modificar_libro(
                    libro_seleccionado.isbn, titulo, autor, peso_kg, valor_cop, categoria, stock
                )
                print(mensaje)
            except ValueError:
                print("Error: Peso, valor y stock deben ser números válidos")
    
    elif op == "13":
        print("\n=== ELIMINAR LIBRO ===")
        listar_libros_compacto(inventario.general)
        libro_seleccionado = seleccionar_libro(inventario.general, "\nSeleccione el libro a eliminar (número) o 0 para cancelar: ")
        if libro_seleccionado:
            confirmar = input(f"¿Está seguro de eliminar '{libro_seleccionado.titulo}'? (s/n): ").strip().lower()
            if confirmar == 's':
                exito, mensaje = gestor_libros.eliminar_libro(libro_seleccionado.isbn)
                print(mensaje)
            else:
                print("Operación cancelada")
    
    elif op == "14":
        texto = input("Título o autor: ").strip()
        if texto:
            resultados = inventario.buscar_lineal_titulo_autor(texto)
            if resultados:
                print(f"\n=== Resultados de búsqueda: '{texto}' ===")
                listar_libros_compacto(resultados)
            else:
                print("No se encontraron resultados")
        else:
            print("Por favor, ingrese un término de búsqueda")
    
    elif op == "15":
        print("\n=== LISTADO COMPLETO DE LIBROS ===")
        listar_libros_completo(inventario.general, mostrar_stock=True)
    
    # GESTIÓN DE ESTANTES
    elif op == "16":
        print("\n=== CREAR ESTANTE ===")
        id_estante = input("ID Estante: ").strip()
        try:
            capacidad = float(input("Capacidad máxima (kg, default 8.0): ").strip() or "8.0")
            exito, mensaje = gestor_estantes.crear_estante(id_estante, capacidad)
            print(mensaje)
        except ValueError:
            print("Error: La capacidad debe ser un número válido")
    
    elif op == "17":
        print("\n=== MODIFICAR ESTANTE ===")
        estantes = gestor_estantes.listar_estantes()
        estante_seleccionado = seleccionar_estante(estantes, "\nSeleccione el estante a modificar (número) o 0 para cancelar: ")
        if estante_seleccionado:
            try:
                nueva_capacidad = float(input(f"Nueva capacidad (actual: {estante_seleccionado.capacidad_max_kg} kg): ").strip())
                exito, mensaje = gestor_estantes.modificar_estante(estante_seleccionado.id_estante, nueva_capacidad)
                print(mensaje)
            except ValueError:
                print("Error: La capacidad debe ser un número válido")
    
    elif op == "18":
        print("\n=== ELIMINAR ESTANTE ===")
        estantes = gestor_estantes.listar_estantes()
        estante_seleccionado = seleccionar_estante(estantes, "\nSeleccione el estante a eliminar (número) o 0 para cancelar: ")
        if estante_seleccionado:
            confirmar = input(f"¿Está seguro de eliminar el estante '{estante_seleccionado.id_estante}'? (s/n): ").strip().lower()
            if confirmar == 's':
                exito, mensaje = gestor_estantes.eliminar_estante(estante_seleccionado.id_estante)
                print(mensaje)
            else:
                print("Operación cancelada")
    
    elif op == "19":
        print("\n=== ASIGNAR LIBRO A ESTANTE ===")
        estantes = gestor_estantes.listar_estantes()
        estante_seleccionado = seleccionar_estante(estantes, "\nSeleccione el estante (número) o 0 para cancelar: ")
        if estante_seleccionado:
            listar_libros_compacto(inventario.general)
            libro_seleccionado = seleccionar_libro(inventario.general, "\nSeleccione el libro a asignar (número) o 0 para cancelar: ")
            if libro_seleccionado:
                exito, mensaje = gestor_estantes.asignar_libro(estante_seleccionado.id_estante, libro_seleccionado.isbn)
                print(mensaje)
    
    elif op == "20":
        print("\n=== REMOVER LIBRO DE ESTANTE ===")
        estantes = gestor_estantes.listar_estantes()
        estante_seleccionado = seleccionar_estante(estantes, "\nSeleccione el estante (número) o 0 para cancelar: ")
        if estante_seleccionado:
            if estante_seleccionado.libros_asignados:
                print(f"\nLibros en el estante {estante_seleccionado.id_estante}:")
                for i, libro in enumerate(estante_seleccionado.libros_asignados, 1):
                    print(f"{i}. {libro.titulo} (ISBN: {libro.isbn})")
                isbn = input("\nISBN del libro a remover: ").strip()
                if isbn:
                    exito, mensaje = gestor_estantes.remover_libro(estante_seleccionado.id_estante, isbn)
                    print(mensaje)
            else:
                print("El estante no tiene libros asignados")
    
    elif op == "21":
        print("\n=== LISTADO DE ESTANTES ===")
        estantes = gestor_estantes.listar_estantes()
        if estantes:
            for estante in estantes:
                print(f"\n{estante}")
                if estante.libros_asignados:
                    print("  Libros asignados:")
                    for libro in estante.libros_asignados:
                        print(f"    - {libro.titulo} ({libro.peso_kg} kg)")
        else:
            print("No hay estantes registrados")
    
    # REPORTES Y ANÁLISIS
    elif op == "22":
        print("\n=== Reporte Global Ordenado por Valor (Merge Sort) ===")
        libros_ordenados = reportes.reporte_global_ordenado_valor()
        listar_libros_completo(libros_ordenados, mostrar_stock=False)
    
    elif op == "23":
        autor = input("Nombre del autor: ").strip()
        if autor:
            valor_total = reportes.valor_total_autor_recursion_pila(autor)
            print(f"\nValor total de libros de '{autor}': ${valor_total:,} COP")
        else:
            print("Por favor, ingrese un nombre de autor")
    
    elif op == "24":
        autor = input("Nombre del autor: ").strip()
        if autor:
            print()
            peso_promedio = reportes.peso_promedio_autor_recursion_cola(autor)
            print(f"\nPeso promedio de libros de '{autor}': {peso_promedio:.2f} kg")
        else:
            print("Por favor, ingrese un nombre de autor")
    
    elif op == "25":
        print("\n=== Fuerza Bruta: Combinaciones de 4 libros > 8kg ===")
        combinaciones = fuerza_bruta_riesgo(inventario.general)
        if combinaciones:
            print(f"Se encontraron {len(combinaciones)} combinaciones:")
            for i, combo in enumerate(combinaciones, 1):
                peso_total = sum(libro.peso_kg for libro in combo)
                print(f"\n{i}. Peso total: {peso_total:.2f} kg")
                for libro in combo:
                    print(f"   - {libro.titulo} ({libro.peso_kg} kg)")
        else:
            print("No se encontraron combinaciones de 4 libros que superen 8kg")
    
    elif op == "26":
        print("\n=== Backtracking: Combinación Óptima (máx valor, ≤8kg) ===")
        mejor_combo, valor_total, peso_total = backtracking_estanteria_optima(inventario.general, 8.0)
        if mejor_combo:
            print(f"Mejor combinación encontrada:")
            print(f"Valor total: ${valor_total:,} COP")
            print(f"Peso total: {peso_total:.2f} kg")
            print("\nLibros incluidos:")
            for libro in mejor_combo:
                print(f"  - {libro.titulo} (${libro.valor_cop:,}, {libro.peso_kg} kg)")
        else:
            print("No se encontró combinación válida")
    
    elif op == "27":
        print("¡Hasta luego!")
        break
    
    else:
        print("Opción no válida")
