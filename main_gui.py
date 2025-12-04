# main_gui.py
"""
Sistema de Gestión de Bibliotecas (SGB) - Interfaz Gráfica
Interfaz moderna con CustomTkinter - Tema café/marrón elegante
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
import sys
import io

from src.utils.persistencia import cargar_libros_csv
from src.estructuras.inventario import GestorInventario
from src.gestores.gestor_prestamos import GestorPrestamos
from src.gestores.gestor_reportes import GestorReportes
from src.gestores.gestor_usuarios import GestorUsuarios
from src.gestores.gestor_libros import GestorLibros
from src.gestores.gestor_estantes import GestorEstantes
from src.algoritmos.estanteria import fuerza_bruta_riesgo, backtracking_estanteria_optima

# Configuración de CustomTkinter - Tema café elegante
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Colores personalizados - Paleta café/marrón elegante
COLORES = {
    "fondo_oscuro": "#2B1810",      # Marrón muy oscuro
    "fondo_medio": "#3D2817",       # Marrón oscuro
    "fondo_claro": "#5C4033",       # Marrón medio
    "accento_principal": "#8B6F47",  # Marrón dorado
    "accento_secundario": "#A67C52", # Marrón claro
    "texto_claro": "#F5E6D3",       # Beige claro
    "texto_oscuro": "#2B1810",      # Marrón oscuro para texto
    "advertencia": "#DAA520",       # Dorado
    "boton_primario": "#8B6F47",    # Marrón dorado
    "boton_secundario": "#A67C52",  # Marrón claro
    "boton_peligro": "#CD5C5C",     # Rojo suave
    "boton_exito": "#6B8E23",       # Verde oliva
    "info": "#8B6F47",              # Marrón dorado
}

class BibliotecaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuración de ventana
        self.title("📚 Gestión de Biblioteca")
        self.geometry("1600x900")
        self.minsize(1400, 800)
        
        # Configurar colores de fondo
        self.configure(fg_color=COLORES["fondo_oscuro"])
        
        # Inicializar gestores
        self.inventario = GestorInventario()
        self.gestor_prestamos = GestorPrestamos(self.inventario)
        self.reportes = GestorReportes(self.inventario)
        self.gestor_usuarios = GestorUsuarios()
        self.gestor_libros = GestorLibros(self.inventario)
        self.gestor_estantes = GestorEstantes(self.inventario)
        
        # Cargar datos
        try:
            libros = cargar_libros_csv("data/libros_iniciales.csv")
            for libro in libros:
                self.inventario.agregar_libro(libro)
            
            # Restaurar libros en estantes después de cargar el inventario
            self.gestor_estantes.restaurar_libros_estantes()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar libros: {str(e)}")
        
        # Crear interfaz
        self.crear_interfaz()
        
        # Actualizar estadísticas iniciales
        self.actualizar_estadisticas()
    
    def crear_interfaz(self):
        # Frame superior compacto con título y pestañas
        frame_superior = ctk.CTkFrame(self, fg_color=COLORES["fondo_medio"], height=50)
        frame_superior.pack(fill="x", padx=20, pady=(15, 0))
        frame_superior.pack_propagate(False)
        
        # Título pequeño a la izquierda
        titulo = ctk.CTkLabel(frame_superior, 
                             text="📚 Gestión de Biblioteca",
                             font=ctk.CTkFont(size=16, weight="bold"),
                             text_color=COLORES["texto_claro"])
        titulo.pack(side="left", padx=20, pady=10)
        
        # Frame principal con pestañas
        self.tabview = ctk.CTkTabview(self, fg_color=COLORES["fondo_medio"], 
                                     segmented_button_fg_color=COLORES["accento_principal"],
                                     segmented_button_selected_color=COLORES["accento_secundario"],
                                     segmented_button_selected_hover_color=COLORES["accento_secundario"],
                                     text_color=COLORES["texto_claro"])
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(5, 20))
        
        # Crear pestañas
        self.tab_prestamos = self.tabview.add("📤 Préstamos")
        self.tab_reservas = self.tabview.add("⏰ Reservas")
        self.tab_libros = self.tabview.add("📖 Libros")
        self.tab_usuarios = self.tabview.add("👥 Usuarios")
        self.tab_estantes = self.tabview.add("🗄️ Estantes")
        self.tab_reportes = self.tabview.add("📊 Reportes")
        
        # Configurar cada pestaña
        self.configurar_pestaña_prestamos()
        self.configurar_pestaña_reservas()
        self.configurar_pestaña_libros()
        self.configurar_pestaña_usuarios()
        self.configurar_pestaña_estantes()
        self.configurar_pestaña_reportes()
    
    def actualizar_estadisticas(self):
        """Método vacío - las estadísticas ya no se muestran en el header"""
        pass
    
    def configurar_pestaña_prestamos(self):
        """Configura la pestaña de préstamos"""
        # Frame izquierdo - Formularios
        frame_izq = ctk.CTkFrame(self.tab_prestamos, fg_color=COLORES["fondo_claro"])
        frame_izq.pack(side="left", fill="both", padx=10, pady=10, expand=False)
        frame_izq.configure(width=450)
        
        # Frame derecho - Lista de préstamos activos y libros
        frame_der = ctk.CTkFrame(self.tab_prestamos, fg_color=COLORES["fondo_claro"])
        frame_der.pack(side="right", fill="both", padx=10, pady=10, expand=True)
        
        # Título
        titulo = ctk.CTkLabel(frame_izq, text="Gestión de Préstamos", 
                             font=ctk.CTkFont(size=24, weight="bold"),
                             text_color=COLORES["texto_claro"])
        titulo.pack(pady=20)
        
        # Sección Prestar
        self.crear_seccion_prestar(frame_izq)
        
        # Sección Devolver
        self.crear_seccion_devolver(frame_izq)
        
        # Sección Historial
        self.crear_seccion_historial(frame_izq)
        
        # Frame derecho con pestañas para préstamos activos y libros
        tabview_der = ctk.CTkTabview(frame_der, fg_color=COLORES["fondo_medio"])
        tabview_der.pack(fill="both", expand=True, padx=5, pady=5)
        
        tab_prestamos_activos = tabview_der.add("📋 Préstamos Activos")
        tab_libros = tabview_der.add("📚 Libros Disponibles")
        
        # Tabla de préstamos activos
        self.crear_tabla_prestamos_activos(tab_prestamos_activos)
        
        # Lista de libros (con botón de refrescar)
        self.crear_tabla_libros_prestamos(tab_libros)
    
    def configurar_pestaña_reservas(self):
        """Configura la pestaña de reservas"""
        # Frame izquierdo - Formulario de reserva
        frame_izq = ctk.CTkFrame(self.tab_reservas, fg_color=COLORES["fondo_claro"])
        frame_izq.pack(side="left", fill="both", padx=10, pady=10, expand=False)
        frame_izq.configure(width=450)
        
        # Frame derecho - Lista de libros sin stock y reservas pendientes
        frame_der = ctk.CTkFrame(self.tab_reservas, fg_color=COLORES["fondo_claro"])
        frame_der.pack(side="right", fill="both", padx=10, pady=10, expand=True)
        
        # Título
        titulo = ctk.CTkLabel(frame_izq, text="Gestión de Reservas", 
                             font=ctk.CTkFont(size=24, weight="bold"),
                             text_color=COLORES["texto_claro"])
        titulo.pack(pady=20)
        
        # Sección Reservar
        self.crear_seccion_reservar(frame_izq)
        
        # Frame derecho con pestañas para libros sin stock y reservas pendientes
        tabview_der = ctk.CTkTabview(frame_der, fg_color=COLORES["fondo_medio"])
        tabview_der.pack(fill="both", expand=True, padx=5, pady=5)
        
        tab_libros_sin_stock = tabview_der.add("📚 Libros Sin Stock")
        tab_reservas_pendientes = tabview_der.add("⏰ Reservas Pendientes")
        
        # Tabla de libros sin stock
        self.crear_tabla_libros_sin_stock(tab_libros_sin_stock)
        
        # Tabla de reservas pendientes
        self.crear_tabla_reservas_pendientes(tab_reservas_pendientes)
    
    def crear_seccion_prestar(self, parent):
        """Crea sección para prestar libros"""
        seccion = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        seccion.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(seccion, text="📤 Prestar Libro", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=10)
        
        ctk.CTkLabel(seccion, text="Libro:", text_color=COLORES["texto_claro"]).pack(anchor="w", padx=15)
        self.combo_libro_prestar = ctk.CTkComboBox(seccion, 
                                                   values=self.obtener_titulos_libros(),
                                                   width=380,
                                                   fg_color=COLORES["fondo_oscuro"],
                                                   button_color=COLORES["accento_principal"],
                                                   button_hover_color=COLORES["accento_secundario"])
        self.combo_libro_prestar.pack(padx=15, pady=5, fill="x")
        
        ctk.CTkLabel(seccion, text="Usuario:", text_color=COLORES["texto_claro"]).pack(anchor="w", padx=15, pady=(10,0))
        self.combo_usuario_prestar = ctk.CTkComboBox(seccion, 
                                                     values=self.obtener_usuarios_para_combo(),
                                                     width=380,
                                                     fg_color=COLORES["fondo_oscuro"],
                                                     button_color=COLORES["accento_principal"],
                                                     button_hover_color=COLORES["accento_secundario"])
        self.combo_usuario_prestar.pack(padx=15, pady=5, fill="x")
        
        btn_prestar = ctk.CTkButton(seccion, text="Prestar", 
                                    command=self.prestar_libro,
                                    fg_color=COLORES["boton_exito"],
                                    hover_color="#5A7A1A",
                                    font=ctk.CTkFont(size=14, weight="bold"))
        btn_prestar.pack(pady=15, fill="x", padx=15)
    
    def crear_seccion_devolver(self, parent):
        """Crea sección para devolver libros"""
        seccion = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        seccion.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(seccion, text="📥 Devolver Libro", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=10)
        
        btn_devolver_seleccionado = ctk.CTkButton(seccion, text="✅ Devolver Préstamo Seleccionado", 
                                     command=self.devolver_prestamo_seleccionado,
                                     fg_color=COLORES["boton_primario"],
                                     hover_color=COLORES["accento_secundario"],
                                     width=380,
                                     height=40,
                                     font=ctk.CTkFont(size=14, weight="bold"))
        btn_devolver_seleccionado.pack(pady=(0, 10), padx=15)
        
        # Botón para refrescar préstamos activos
        btn_refrescar_prestamos = ctk.CTkButton(seccion, text="🔄 Refrescar Préstamos", 
                                               command=self.refrescar_tabla_prestamos_activos,
                                               fg_color=COLORES["boton_secundario"],
                                               hover_color=COLORES["accento_principal"],
                                               width=380,
                                               height=30,
                                               font=ctk.CTkFont(size=12))
        btn_refrescar_prestamos.pack(pady=5, padx=15)
    
    def crear_seccion_reservar(self, parent):
        """Crea sección para reservar libros (solo libros sin stock)"""
        seccion = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        seccion.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(seccion, text="⏰ Reservar Libro (Sin Stock)", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=10)
        
        ctk.CTkLabel(seccion, text="Libro (solo sin stock):", text_color=COLORES["texto_claro"]).pack(anchor="w", padx=15)
        self.combo_libro_reservar = ctk.CTkComboBox(seccion, 
                                                    values=self.obtener_titulos_libros_sin_stock(),
                                                    width=380,
                                                    fg_color=COLORES["fondo_oscuro"],
                                                    button_color=COLORES["accento_principal"],
                                                    button_hover_color=COLORES["accento_secundario"])
        self.combo_libro_reservar.pack(padx=15, pady=5, fill="x")
        
        ctk.CTkLabel(seccion, text="Usuario:", text_color=COLORES["texto_claro"]).pack(anchor="w", padx=15, pady=(10,0))
        self.combo_usuario_reservar = ctk.CTkComboBox(seccion, 
                                                      values=self.obtener_usuarios_para_combo(),
                                                      width=380,
                                                      fg_color=COLORES["fondo_oscuro"],
                                                      button_color=COLORES["accento_principal"],
                                                      button_hover_color=COLORES["accento_secundario"])
        self.combo_usuario_reservar.pack(padx=15, pady=5, fill="x")
        
        btn_reservar = ctk.CTkButton(seccion, text="⏰ Reservar Libro", 
                                     command=self.reservar_libro,
                                     fg_color=COLORES["advertencia"],
                                     hover_color="#B8941A",
                                     font=ctk.CTkFont(size=14, weight="bold"))
        btn_reservar.pack(pady=15, fill="x", padx=15)
        
        # Botón para refrescar lista de libros sin stock
        btn_refrescar_reservas = ctk.CTkButton(seccion, text="🔄 Refrescar Libros Sin Stock", 
                                               command=self.refrescar_combo_reservas,
                                               fg_color=COLORES["boton_secundario"],
                                               hover_color=COLORES["accento_principal"],
                                               width=380,
                                               height=30,
                                               font=ctk.CTkFont(size=12))
        btn_refrescar_reservas.pack(pady=5, padx=15)
    
    def crear_seccion_historial(self, parent):
        """Crea sección para consultar historial (Pila LIFO) y reservas (Cola FIFO)"""
        seccion = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        seccion.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(seccion, text="📋 Historial y Reservas", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=10)
        
        # Historial (Pila LIFO)
        ctk.CTkLabel(seccion, text="Historial de Préstamos (Pila LIFO):", 
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color=COLORES["accento_secundario"]).pack(anchor="w", padx=15, pady=(5, 0))
        
        ctk.CTkLabel(seccion, text="Usuario:", text_color=COLORES["texto_claro"]).pack(anchor="w", padx=15, pady=(5, 0))
        self.combo_usuario_historial = ctk.CTkComboBox(seccion, 
                                                       values=self.obtener_usuarios_para_combo(),
                                                       width=380,
                                                       fg_color=COLORES["fondo_oscuro"],
                                                       button_color=COLORES["accento_principal"],
                                                       button_hover_color=COLORES["accento_secundario"])
        self.combo_usuario_historial.pack(padx=15, pady=5, fill="x")
        
        btn_historial = ctk.CTkButton(seccion, text="📋 Ver Historial (Pila LIFO)", 
                                      command=self.consultar_historial,
                                      fg_color=COLORES["info"],
                                      hover_color=COLORES["accento_secundario"],
                                      font=ctk.CTkFont(size=13, weight="bold"))
        btn_historial.pack(pady=(5, 10), fill="x", padx=15)
        
        # Separador
        ctk.CTkLabel(seccion, text="─" * 50, 
                    text_color=COLORES["accento_principal"]).pack(pady=5)
        
        # Reservas (Cola FIFO)
        ctk.CTkLabel(seccion, text="Reservas Pendientes (Cola FIFO):", 
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color=COLORES["accento_secundario"]).pack(anchor="w", padx=15, pady=(5, 0))
        
        btn_reservas = ctk.CTkButton(seccion, text="📋 Ver Todas las Reservas (Cola FIFO)", 
                                     command=self.mostrar_reservas,
                                     fg_color=COLORES["boton_secundario"],
                                     hover_color=COLORES["accento_principal"],
                                     font=ctk.CTkFont(size=13, weight="bold"))
        btn_reservas.pack(pady=(5, 15), fill="x", padx=15)
    
    def configurar_pestaña_libros(self):
        """Configura la pestaña de libros"""
        # Frame superior - Búsqueda y acciones
        frame_superior = ctk.CTkFrame(self.tab_libros, fg_color=COLORES["fondo_claro"])
        frame_superior.pack(fill="x", padx=10, pady=10)
        
        # Búsqueda
        search_frame = ctk.CTkFrame(frame_superior, fg_color="transparent")
        search_frame.pack(side="left", padx=10, pady=10)
        
        ctk.CTkLabel(search_frame, text="🔍 Buscar:", 
                    font=ctk.CTkFont(size=16, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(side="left", padx=5)
        self.entry_buscar_libro = ctk.CTkEntry(search_frame, width=400, 
                                               placeholder_text="Título o autor...",
                                               fg_color=COLORES["fondo_oscuro"],
                                               border_color=COLORES["accento_principal"])
        self.entry_buscar_libro.pack(side="left", padx=5)
        self.entry_buscar_libro.bind("<KeyRelease>", self.buscar_libros_tiempo_real)
        
        btn_buscar = ctk.CTkButton(search_frame, text="Buscar", 
                                  command=self.buscar_libros,
                                  fg_color=COLORES["boton_primario"],
                                  width=100)
        btn_buscar.pack(side="left", padx=5)
        
        # Botones de acción
        action_frame = ctk.CTkFrame(frame_superior, fg_color="transparent")
        action_frame.pack(side="right", padx=10, pady=10)
        
        btn_refrescar = ctk.CTkButton(action_frame, text="🔄 Refrescar", 
                                     command=self.refrescar_tabla_libros,
                                     fg_color=COLORES["boton_secundario"],
                                     width=120)
        btn_refrescar.pack(side="right", padx=5)
        
        btn_crear = ctk.CTkButton(action_frame, text="➕ Crear Libro", 
                                 command=self.mostrar_dialogo_crear_libro,
                                 fg_color=COLORES["boton_exito"],
                                 width=140)
        btn_crear.pack(side="right", padx=5)
        
        # Frame inferior - Tabla de libros
        frame_inferior = ctk.CTkFrame(self.tab_libros, fg_color=COLORES["fondo_claro"])
        frame_inferior.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Frame de acciones para tabla
        frame_acciones = ctk.CTkFrame(frame_inferior, fg_color="transparent")
        frame_acciones.pack(fill="x", padx=10, pady=5)
        
        btn_modificar = ctk.CTkButton(frame_acciones, text="✏️ Modificar", 
                                     command=self.modificar_libro_seleccionado,
                                     fg_color=COLORES["boton_primario"],
                                     width=120)
        btn_modificar.pack(side="left", padx=5)
        
        btn_eliminar = ctk.CTkButton(frame_acciones, text="🗑️ Eliminar", 
                                    command=self.eliminar_libro_seleccionado,
                                    fg_color=COLORES["boton_peligro"],
                                    width=120)
        btn_eliminar.pack(side="left", padx=5)
        
        self.crear_tabla_libros_completa(frame_inferior)
    
    def configurar_pestaña_usuarios(self):
        """Configura la pestaña de usuarios"""
        frame_superior = ctk.CTkFrame(self.tab_usuarios, fg_color=COLORES["fondo_claro"])
        frame_superior.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(frame_superior, text="👥 Gestión de Usuarios", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(side="left", padx=20, pady=10)
        
        action_frame = ctk.CTkFrame(frame_superior, fg_color="transparent")
        action_frame.pack(side="right", padx=20, pady=10)
        
        btn_refrescar = ctk.CTkButton(action_frame, text="🔄 Refrescar", 
                                     command=self.refrescar_tabla_usuarios,
                                     fg_color=COLORES["boton_secundario"],
                                     width=120)
        btn_refrescar.pack(side="right", padx=5)
        
        btn_crear_usuario = ctk.CTkButton(action_frame, text="➕ Crear Usuario", 
                                         command=self.mostrar_dialogo_crear_usuario,
                                         fg_color=COLORES["boton_exito"],
                                         width=140)
        btn_crear_usuario.pack(side="right", padx=5)
        
        frame_inferior = ctk.CTkFrame(self.tab_usuarios, fg_color=COLORES["fondo_claro"])
        frame_inferior.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Frame de acciones
        frame_acciones = ctk.CTkFrame(frame_inferior, fg_color="transparent")
        frame_acciones.pack(fill="x", padx=10, pady=5)
        
        btn_modificar = ctk.CTkButton(frame_acciones, text="✏️ Modificar", 
                                     command=self.modificar_usuario_seleccionado,
                                     fg_color=COLORES["boton_primario"],
                                     width=120)
        btn_modificar.pack(side="left", padx=5)
        
        btn_eliminar = ctk.CTkButton(frame_acciones, text="🗑️ Eliminar", 
                                    command=self.eliminar_usuario_seleccionado,
                                    fg_color=COLORES["boton_peligro"],
                                    width=120)
        btn_eliminar.pack(side="left", padx=5)
        
        self.crear_tabla_usuarios(frame_inferior)
    
    def configurar_pestaña_estantes(self):
        """Configura la pestaña de estantes"""
        frame_superior = ctk.CTkFrame(self.tab_estantes, fg_color=COLORES["fondo_claro"])
        frame_superior.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(frame_superior, text="🗄️ Gestión de Estantes", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(side="left", padx=20, pady=10)
        
        action_frame = ctk.CTkFrame(frame_superior, fg_color="transparent")
        action_frame.pack(side="right", padx=20, pady=10)
        
        btn_refrescar = ctk.CTkButton(action_frame, text="🔄 Refrescar", 
                                     command=self.refrescar_tabla_estantes,
                                     fg_color=COLORES["boton_secundario"],
                                     width=120)
        btn_refrescar.pack(side="right", padx=5)
        
        btn_crear_estante = ctk.CTkButton(action_frame, text="➕ Crear Estante", 
                                         command=self.mostrar_dialogo_crear_estante,
                                         fg_color=COLORES["boton_exito"],
                                         width=140)
        btn_crear_estante.pack(side="right", padx=5)
        
        frame_inferior = ctk.CTkFrame(self.tab_estantes, fg_color=COLORES["fondo_claro"])
        frame_inferior.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Frame de acciones
        frame_acciones = ctk.CTkFrame(frame_inferior, fg_color="transparent")
        frame_acciones.pack(fill="x", padx=10, pady=5)
        
        btn_modificar = ctk.CTkButton(frame_acciones, text="✏️ Modificar", 
                                     command=self.modificar_estante_seleccionado,
                                     fg_color=COLORES["boton_primario"],
                                     width=120)
        btn_modificar.pack(side="left", padx=5)
        
        btn_asignar = ctk.CTkButton(frame_acciones, text="📦 Asignar Libro", 
                                   command=self.asignar_libro_estante,
                                   fg_color=COLORES["boton_secundario"],
                                   width=140)
        btn_asignar.pack(side="left", padx=5)
        
        btn_remover = ctk.CTkButton(frame_acciones, text="📤 Remover Libro", 
                                   command=self.remover_libro_estante,
                                   fg_color=COLORES["advertencia"],
                                   width=140)
        btn_remover.pack(side="left", padx=5)
        
        btn_eliminar = ctk.CTkButton(frame_acciones, text="🗑️ Eliminar", 
                                    command=self.eliminar_estante_seleccionado,
                                    fg_color=COLORES["boton_peligro"],
                                    width=120)
        btn_eliminar.pack(side="left", padx=5)
        
        self.crear_tabla_estantes(frame_inferior)
    
    def configurar_pestaña_reportes(self):
        """Configura la pestaña de reportes"""
        frame_principal = ctk.CTkFrame(self.tab_reportes, fg_color=COLORES["fondo_claro"])
        frame_principal.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame_principal, text="📊 Reportes y Análisis", 
                    font=ctk.CTkFont(size=28, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=20)
        
        # Grid de botones de reportes - Responsive
        frame_botones = ctk.CTkFrame(frame_principal, fg_color="transparent")
        frame_botones.pack(fill="x", padx=20, pady=20)
        
        # Configurar columnas para que se expandan
        frame_botones.grid_columnconfigure(0, weight=1)
        frame_botones.grid_columnconfigure(1, weight=1)
        
        botones_reportes = [
            ("📈 Reporte Global\n(Merge Sort)", self.generar_reporte_global, COLORES["boton_primario"]),
            ("💰 Valor Total por Autor\n(Recursión Pila)", self.reporte_valor_autor, COLORES["boton_exito"]),
            ("⚖️ Peso Promedio por Autor\n(Recursión Cola)", self.reporte_peso_autor, COLORES["advertencia"]),
            ("⚠️ Fuerza Bruta\n(Combinaciones >8kg)", self.reporte_fuerza_bruta, COLORES["boton_peligro"]),
            ("🎯 Backtracking\n(Combinación Óptima)", self.reporte_backtracking, COLORES["info"]),
        ]
        
        for i, (texto, comando, color) in enumerate(botones_reportes):
            row = i // 2
            col = i % 2
            btn = ctk.CTkButton(frame_botones, text=texto, command=comando,
                               fg_color=color, 
                               height=100,
                               font=ctk.CTkFont(size=14, weight="bold"),
                               corner_radius=10)
            btn.grid(row=row, column=col, padx=15, pady=15, sticky="ew")
        
        # Nota informativa
        info_label = ctk.CTkLabel(frame_principal, 
                                 text="💡 Los reportes se mostrarán en una ventana emergente",
                                 font=ctk.CTkFont(size=12),
                                 text_color=COLORES["accento_secundario"])
        info_label.pack(pady=20)
    
    def crear_tabla_libros(self, parent, titulo):
        """Crea una tabla de libros con scrollbar"""
        # Frame para título y botón de refrescar
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header_frame, text=titulo, 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(side="left", padx=10)
        
        # Botón de refrescar libros (solo si estamos en la pestaña de préstamos)
        if "Préstamos" in str(parent):
            btn_refrescar_libros = ctk.CTkButton(header_frame, text="🔄 Refrescar Libros", 
                                               command=self.refrescar_tabla_libros,
                                               fg_color=COLORES["boton_secundario"],
                                               hover_color=COLORES["accento_principal"],
                                               width=150,
                                               height=30,
                                               font=ctk.CTkFont(size=12))
            btn_refrescar_libros.pack(side="right", padx=10)
        
        # Frame para tabla y scrollbar
        frame_tabla = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview con scrollbar
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.tree_libros = ttk.Treeview(frame_tabla, 
                                       columns=("ISBN", "Título", "Autor", "Stock", "Valor", "Peso"),
                                       show="headings",
                                       yscrollcommand=scrollbar.set,
                                       height=20)
        
        # Configurar estilo
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=COLORES["fondo_oscuro"],
                       foreground=COLORES["texto_claro"],
                       fieldbackground=COLORES["fondo_oscuro"],
                       rowheight=25)
        style.configure("Treeview.Heading",
                       background=COLORES["accento_principal"],
                       foreground=COLORES["texto_claro"],
                       font=("Arial", 10, "bold"))
        style.map("Treeview",
                 background=[("selected", COLORES["accento_secundario"])])
        
        # Configurar columnas
        self.tree_libros.heading("ISBN", text="ISBN")
        self.tree_libros.heading("Título", text="Título")
        self.tree_libros.heading("Autor", text="Autor")
        self.tree_libros.heading("Stock", text="Stock")
        self.tree_libros.heading("Valor", text="Valor (COP)")
        self.tree_libros.heading("Peso", text="Peso (kg)")
        
        self.tree_libros.column("ISBN", width=150)
        self.tree_libros.column("Título", width=300)
        self.tree_libros.column("Autor", width=200)
        self.tree_libros.column("Stock", width=80, anchor="center")
        self.tree_libros.column("Valor", width=120, anchor="e")
        self.tree_libros.column("Peso", width=80, anchor="center")
        
        self.tree_libros.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.tree_libros.yview)
        
        # Cargar datos
        self.refrescar_tabla_libros()
    
    def crear_tabla_libros_prestamos(self, parent):
        """Crea tabla de libros para la pestaña de préstamos con botón de refrescar"""
        # Frame para título y botón de refrescar
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header_frame, text="📚 Libros Disponibles", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(side="left", padx=10)
        
        btn_refrescar_libros = ctk.CTkButton(header_frame, text="🔄 Refrescar Libros", 
                                           command=self.refrescar_tabla_libros,
                                           fg_color=COLORES["boton_secundario"],
                                           hover_color=COLORES["accento_principal"],
                                           width=150,
                                           height=30,
                                           font=ctk.CTkFont(size=12))
        btn_refrescar_libros.pack(side="right", padx=10)
        
        # Frame para tabla y scrollbar
        frame_tabla = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview con scrollbar
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.tree_libros_prestamos = ttk.Treeview(frame_tabla, 
                                       columns=("ISBN", "Título", "Autor", "Stock", "Valor", "Peso"),
                                       show="headings",
                                       yscrollcommand=scrollbar.set,
                                       height=20)
        
        # Configurar estilo
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=COLORES["fondo_oscuro"],
                       foreground=COLORES["texto_claro"],
                       fieldbackground=COLORES["fondo_oscuro"],
                       rowheight=25)
        style.configure("Treeview.Heading",
                       background=COLORES["accento_principal"],
                       foreground=COLORES["texto_claro"],
                       font=("Arial", 10, "bold"))
        style.map("Treeview",
                 background=[("selected", COLORES["accento_secundario"])])
        
        # Configurar columnas
        self.tree_libros_prestamos.heading("ISBN", text="ISBN")
        self.tree_libros_prestamos.heading("Título", text="Título")
        self.tree_libros_prestamos.heading("Autor", text="Autor")
        self.tree_libros_prestamos.heading("Stock", text="Stock")
        self.tree_libros_prestamos.heading("Valor", text="Valor (COP)")
        self.tree_libros_prestamos.heading("Peso", text="Peso (kg)")
        
        self.tree_libros_prestamos.column("ISBN", width=150)
        self.tree_libros_prestamos.column("Título", width=300)
        self.tree_libros_prestamos.column("Autor", width=200)
        self.tree_libros_prestamos.column("Stock", width=80, anchor="center")
        self.tree_libros_prestamos.column("Valor", width=120, anchor="e")
        self.tree_libros_prestamos.column("Peso", width=80, anchor="center")
        
        self.tree_libros_prestamos.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.tree_libros_prestamos.yview)
        
        # Cargar datos
        self.refrescar_tabla_libros_prestamos()
    
    def refrescar_tabla_libros_prestamos(self):
        """Actualiza la tabla de libros en la pestaña de préstamos"""
        # Limpiar tabla
        for item in self.tree_libros_prestamos.get_children():
            self.tree_libros_prestamos.delete(item)
        
        # Agregar libros
        for libro in self.inventario.general:
            stock_display = f"{libro.stock} ✓" if libro.stock > 0 else "0 ✗"
            self.tree_libros_prestamos.insert("", "end", 
                                   values=(libro.isbn, libro.titulo, libro.autor,
                                          stock_display,
                                          f"${libro.valor_cop:,}",
                                          f"{libro.peso_kg}"))
    
    def crear_tabla_libros_sin_stock(self, parent):
        """Crea tabla de libros sin stock (disponibles para reserva)"""
        # Frame para título y botón de refrescar
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header_frame, text="📚 Libros Sin Stock (Disponibles para Reserva)", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(side="left", padx=10)
        
        btn_refrescar = ctk.CTkButton(header_frame, text="🔄 Refrescar", 
                                     command=self.refrescar_tabla_libros_sin_stock,
                                     fg_color=COLORES["boton_secundario"],
                                     hover_color=COLORES["accento_principal"],
                                     width=120,
                                     height=30,
                                     font=ctk.CTkFont(size=12))
        btn_refrescar.pack(side="right", padx=10)
        
        # Frame para tabla y scrollbar
        frame_tabla = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview con scrollbar
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.tree_libros_sin_stock = ttk.Treeview(frame_tabla, 
                                       columns=("ISBN", "Título", "Autor", "Valor", "Peso"),
                                       show="headings",
                                       yscrollcommand=scrollbar.set,
                                       height=20)
        
        # Configurar estilo
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=COLORES["fondo_oscuro"],
                       foreground=COLORES["texto_claro"],
                       fieldbackground=COLORES["fondo_oscuro"],
                       rowheight=25)
        style.configure("Treeview.Heading",
                       background=COLORES["advertencia"],
                       foreground=COLORES["texto_claro"],
                       font=("Arial", 10, "bold"))
        style.map("Treeview",
                 background=[("selected", COLORES["accento_secundario"])])
        
        # Configurar columnas
        self.tree_libros_sin_stock.heading("ISBN", text="ISBN")
        self.tree_libros_sin_stock.heading("Título", text="Título")
        self.tree_libros_sin_stock.heading("Autor", text="Autor")
        self.tree_libros_sin_stock.heading("Valor", text="Valor (COP)")
        self.tree_libros_sin_stock.heading("Peso", text="Peso (kg)")
        
        self.tree_libros_sin_stock.column("ISBN", width=150)
        self.tree_libros_sin_stock.column("Título", width=350)
        self.tree_libros_sin_stock.column("Autor", width=250)
        self.tree_libros_sin_stock.column("Valor", width=150, anchor="e")
        self.tree_libros_sin_stock.column("Peso", width=100, anchor="center")
        
        self.tree_libros_sin_stock.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.tree_libros_sin_stock.yview)
        
        # Cargar datos
        self.refrescar_tabla_libros_sin_stock()
    
    def refrescar_tabla_libros_sin_stock(self):
        """Actualiza la tabla de libros sin stock"""
        if not hasattr(self, 'tree_libros_sin_stock'):
            return
        
        # Limpiar tabla
        for item in self.tree_libros_sin_stock.get_children():
            self.tree_libros_sin_stock.delete(item)
        
        # Agregar solo libros sin stock
        for libro in self.inventario.general:
            if libro.stock == 0:
                self.tree_libros_sin_stock.insert("", "end", 
                                       values=(libro.isbn, libro.titulo, libro.autor,
                                              f"${libro.valor_cop:,}",
                                              f"{libro.peso_kg}"))
    
    def crear_tabla_reservas_pendientes(self, parent):
        """Crea tabla de reservas pendientes (Cola FIFO)"""
        # Frame para título y botón de refrescar
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header_frame, text="⏰ Reservas Pendientes (Cola FIFO)", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(side="left", padx=10)
        
        btn_refrescar = ctk.CTkButton(header_frame, text="🔄 Refrescar", 
                                     command=self.refrescar_tabla_reservas_pendientes,
                                     fg_color=COLORES["boton_secundario"],
                                     hover_color=COLORES["accento_principal"],
                                     width=120,
                                     height=30,
                                     font=ctk.CTkFont(size=12))
        btn_refrescar.pack(side="right", padx=10)
        
        # Frame para tabla y scrollbar
        frame_tabla = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview con scrollbar
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.tree_reservas_pendientes = ttk.Treeview(frame_tabla, 
                                       columns=("ISBN", "Título", "Usuario", "Posición"),
                                       show="headings",
                                       yscrollcommand=scrollbar.set,
                                       height=20)
        
        # Configurar estilo
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=COLORES["fondo_oscuro"],
                       foreground=COLORES["texto_claro"],
                       fieldbackground=COLORES["fondo_oscuro"],
                       rowheight=25)
        style.configure("Treeview.Heading",
                       background=COLORES["info"],
                       foreground=COLORES["texto_claro"],
                       font=("Arial", 10, "bold"))
        style.map("Treeview",
                 background=[("selected", COLORES["accento_secundario"])])
        
        # Configurar columnas
        self.tree_reservas_pendientes.heading("ISBN", text="ISBN")
        self.tree_reservas_pendientes.heading("Título", text="Título del Libro")
        self.tree_reservas_pendientes.heading("Usuario", text="ID Usuario")
        self.tree_reservas_pendientes.heading("Posición", text="Posición en Cola")
        
        self.tree_reservas_pendientes.column("ISBN", width=150)
        self.tree_reservas_pendientes.column("Título", width=400)
        self.tree_reservas_pendientes.column("Usuario", width=200)
        self.tree_reservas_pendientes.column("Posición", width=150, anchor="center")
        
        self.tree_reservas_pendientes.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.tree_reservas_pendientes.yview)
        
        # Cargar datos
        self.refrescar_tabla_reservas_pendientes()
    
    def refrescar_tabla_reservas_pendientes(self):
        """Actualiza la tabla de reservas pendientes"""
        if not hasattr(self, 'tree_reservas_pendientes'):
            return
        
        # Limpiar tabla
        for item in self.tree_reservas_pendientes.get_children():
            self.tree_reservas_pendientes.delete(item)
        
        # Obtener reservas
        reservas = self.gestor_prestamos.listar_reservas()
        
        # Agregar reservas a la tabla
        for isbn, usuarios in reservas.items():
            encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
            titulo = libro.titulo if encontrado else "Libro no encontrado"
            
            # Agregar cada usuario en la cola con su posición
            for posicion, user_id in enumerate(usuarios, 1):
                posicion_texto = f"{posicion} {'← PRÓXIMO' if posicion == 1 else ''}"
                self.tree_reservas_pendientes.insert("", "end", 
                                           values=(isbn, titulo, user_id, posicion_texto))
    
    def crear_tabla_libros_completa(self, parent):
        """Tabla completa de libros con acciones"""
        self.crear_tabla_libros(parent, "📖 Catálogo de Libros")
    
    def crear_tabla_usuarios(self, parent):
        """Crea tabla de usuarios"""
        ctk.CTkLabel(parent, text="👥 Usuarios Registrados", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=10)
        
        frame_tabla = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.tree_usuarios = ttk.Treeview(frame_tabla,
                                         columns=("ID", "Nombre"),
                                         show="headings",
                                         yscrollcommand=scrollbar.set)
        
        # Aplicar estilo
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=COLORES["fondo_oscuro"],
                       foreground=COLORES["texto_claro"],
                       fieldbackground=COLORES["fondo_oscuro"])
        style.configure("Treeview.Heading",
                       background=COLORES["accento_principal"],
                       foreground=COLORES["texto_claro"])
        style.map("Treeview",
                 background=[("selected", COLORES["accento_secundario"])])
        
        self.tree_usuarios.heading("ID", text="ID Usuario")
        self.tree_usuarios.heading("Nombre", text="Nombre Completo")
        
        self.tree_usuarios.column("ID", width=250)
        self.tree_usuarios.column("Nombre", width=600)
        
        self.tree_usuarios.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.tree_usuarios.yview)
        
        self.refrescar_tabla_usuarios()
    
    def crear_tabla_estantes(self, parent):
        """Crea tabla de estantes"""
        ctk.CTkLabel(parent, text="🗄️ Estantes Registrados", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=10)
        
        frame_tabla = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.tree_estantes = ttk.Treeview(frame_tabla,
                                         columns=("ID", "Capacidad", "Libros", "Peso Actual", "Espacio"),
                                         show="headings",
                                         yscrollcommand=scrollbar.set)
        
        # Aplicar estilo
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=COLORES["fondo_oscuro"],
                       foreground=COLORES["texto_claro"],
                       fieldbackground=COLORES["fondo_oscuro"])
        style.configure("Treeview.Heading",
                       background=COLORES["accento_principal"],
                       foreground=COLORES["texto_claro"])
        style.map("Treeview",
                 background=[("selected", COLORES["accento_secundario"])])
        
        self.tree_estantes.heading("ID", text="ID Estante")
        self.tree_estantes.heading("Capacidad", text="Capacidad (kg)")
        self.tree_estantes.heading("Libros", text="Libros")
        self.tree_estantes.heading("Peso Actual", text="Peso Actual (kg)")
        self.tree_estantes.heading("Espacio", text="Espacio Disponible (kg)")
        
        self.tree_estantes.column("ID", width=150)
        self.tree_estantes.column("Capacidad", width=120, anchor="center")
        self.tree_estantes.column("Libros", width=100, anchor="center")
        self.tree_estantes.column("Peso Actual", width=140, anchor="center")
        self.tree_estantes.column("Espacio", width=150, anchor="center")
        
        self.tree_estantes.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.tree_estantes.yview)
        
        self.refrescar_tabla_estantes()
    
    # Métodos de funcionalidad
    def obtener_titulos_libros(self):
        """Obtiene lista de títulos para combobox"""
        return [f"{libro.titulo} ({libro.isbn})" for libro in self.inventario.general]
    
    def obtener_titulos_libros_sin_stock(self):
        """Obtiene lista de títulos de libros sin stock (para reservas)"""
        return [f"{libro.titulo} ({libro.isbn})" for libro in self.inventario.general if libro.stock == 0]
    
    def obtener_autores_unicos(self):
        """Obtiene lista de autores únicos del inventario"""
        autores = set()
        for libro in self.inventario.general:
            autores.add(libro.autor)
        return sorted(list(autores))
    
    def obtener_usuarios_para_combo(self):
        """Obtiene lista de usuarios en formato para combobox: 'ID - Nombre'"""
        usuarios = self.gestor_usuarios.listar_usuarios()
        return [f"{usuario.id_usuario} - {usuario.nombre}" for usuario in usuarios]
    
    def obtener_prestamos_activos(self):
        """Obtiene lista de préstamos activos (todos los préstamos del historial)"""
        prestamos_activos = []
        for usuario_id, pila in self.gestor_prestamos.historial_usuarios.items():
            historial = pila.to_list()
            for prestamo in historial:
                isbn = prestamo.get('isbn', '')
                fecha = prestamo.get('fecha', '')
                encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
                if encontrado:
                    prestamos_activos.append({
                        'usuario_id': usuario_id,
                        'isbn': isbn,
                        'titulo': libro.titulo,
                        'fecha': fecha
                    })
        return prestamos_activos
    
    def crear_tabla_prestamos_activos(self, parent):
        """Crea tabla de préstamos activos"""
        ctk.CTkLabel(parent, text="📋 Préstamos Activos", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=10)
        
        frame_tabla = ctk.CTkFrame(parent, fg_color=COLORES["fondo_medio"])
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.tree_prestamos_activos = ttk.Treeview(frame_tabla,
                                                   columns=("Usuario", "ISBN", "Título", "Fecha"),
                                                   show="headings",
                                                   yscrollcommand=scrollbar.set)
        
        # Aplicar estilo
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=COLORES["fondo_oscuro"],
                       foreground=COLORES["texto_claro"],
                       fieldbackground=COLORES["fondo_oscuro"])
        style.configure("Treeview.Heading",
                       background=COLORES["accento_principal"],
                       foreground=COLORES["texto_claro"])
        style.map("Treeview",
                 background=[("selected", COLORES["accento_secundario"])])
        
        self.tree_prestamos_activos.heading("Usuario", text="ID Usuario")
        self.tree_prestamos_activos.heading("ISBN", text="ISBN")
        self.tree_prestamos_activos.heading("Título", text="Título")
        self.tree_prestamos_activos.heading("Fecha", text="Fecha Préstamo")
        
        self.tree_prestamos_activos.column("Usuario", width=150)
        self.tree_prestamos_activos.column("ISBN", width=150)
        self.tree_prestamos_activos.column("Título", width=300)
        self.tree_prestamos_activos.column("Fecha", width=120)
        
        self.tree_prestamos_activos.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.tree_prestamos_activos.yview)
        
        self.refrescar_tabla_prestamos_activos()
    
    def refrescar_tabla_prestamos_activos(self):
        """Actualiza la tabla de préstamos activos"""
        for item in self.tree_prestamos_activos.get_children():
            self.tree_prestamos_activos.delete(item)
        
        prestamos = self.obtener_prestamos_activos()
        for prestamo in prestamos:
            self.tree_prestamos_activos.insert("", "end",
                                              values=(prestamo['usuario_id'],
                                                     prestamo['isbn'],
                                                     prestamo['titulo'],
                                                     prestamo['fecha']))
    
    def refrescar_tabla_libros(self):
        """Actualiza la tabla de libros"""
        # Limpiar tabla
        for item in self.tree_libros.get_children():
            self.tree_libros.delete(item)
        
        # Agregar libros
        for libro in self.inventario.general:
            stock_display = f"{libro.stock} ✓" if libro.stock > 0 else "0 ✗"
            self.tree_libros.insert("", "end", 
                                   values=(libro.isbn, libro.titulo, libro.autor,
                                          stock_display,
                                          f"${libro.valor_cop:,}",
                                          f"{libro.peso_kg}"))
        self.actualizar_estadisticas()
    
    def refrescar_tabla_usuarios(self):
        """Actualiza la tabla de usuarios"""
        for item in self.tree_usuarios.get_children():
            self.tree_usuarios.delete(item)
        
        usuarios = self.gestor_usuarios.listar_usuarios()
        for usuario in usuarios:
            self.tree_usuarios.insert("", "end", 
                                     values=(usuario.id_usuario, usuario.nombre))
        self.actualizar_estadisticas()
    
    def refrescar_tabla_estantes(self):
        """Actualiza la tabla de estantes"""
        for item in self.tree_estantes.get_children():
            self.tree_estantes.delete(item)
        
        estantes = self.gestor_estantes.listar_estantes()
        for estante in estantes:
            peso_act = estante.peso_actual()
            espacio = estante.espacio_disponible()
            self.tree_estantes.insert("", "end",
                                     values=(estante.id_estante,
                                            f"{estante.capacidad_max_kg}",
                                            len(estante.libros_asignados),
                                            f"{peso_act:.2f}",
                                            f"{espacio:.2f}"))
        self.actualizar_estadisticas()
    
    def prestar_libro(self):
        """Maneja el préstamo de un libro"""
        seleccion = self.combo_libro_prestar.get()
        if not seleccion:
            messagebox.showerror("Error", "Seleccione un libro")
            return
        
        # Extraer ISBN del formato "Título (ISBN)"
        try:
            isbn = seleccion.split("(")[1].rstrip(")")
        except:
            messagebox.showerror("Error", "Formato de libro inválido")
            return
        
        seleccion_usuario = self.combo_usuario_prestar.get()
        if not seleccion_usuario:
            messagebox.showerror("Error", "Seleccione un usuario")
            return
        
        # Extraer ID de usuario del formato "ID - Nombre"
        try:
            usuario_id = seleccion_usuario.split(" - ")[0].strip()
        except:
            messagebox.showerror("Error", "Formato de usuario inválido")
            return
        
        resultado = self.gestor_prestamos.prestar_libro(isbn, usuario_id)
        messagebox.showinfo("Préstamo", resultado)
        self.refrescar_tabla_libros()
        if hasattr(self, 'tree_libros_prestamos'):
            self.refrescar_tabla_libros_prestamos()
        self.refrescar_tabla_prestamos_activos()
        self.combo_libro_prestar.set("")
        self.combo_usuario_prestar.set("")
        # Actualizar combos
        self.combo_libro_prestar.configure(values=self.obtener_titulos_libros())
        self.combo_libro_reservar.configure(values=self.obtener_titulos_libros_sin_stock())
        self.combo_usuario_prestar.configure(values=self.obtener_usuarios_para_combo())
        self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
        self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
    
    def devolver_prestamo_seleccionado(self):
        """Maneja la devolución de un préstamo seleccionado en la tabla"""
        seleccion = self.tree_prestamos_activos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un préstamo de la tabla para devolver")
            return
        
        try:
            item = self.tree_prestamos_activos.item(seleccion[0])
            if not item or 'values' not in item or len(item['values']) < 3:
                messagebox.showerror("Error", "No se pudo obtener la información del préstamo")
                return
            
            usuario_id = str(item['values'][0]).strip()
            isbn = str(item['values'][1]).strip()
            titulo = str(item['values'][2]).strip()
            
            if messagebox.askyesno("Confirmar Devolución", 
                                  f"¿Devolver '{titulo}' prestado a {usuario_id}?"):
                resultado = self.gestor_prestamos.devolver_libro(isbn, usuario_id)
                messagebox.showinfo("Devolución", resultado)
                
                # Actualizar todas las tablas
                self.refrescar_tabla_libros()
                if hasattr(self, 'tree_libros_prestamos'):
                    self.refrescar_tabla_libros_prestamos()
                self.refrescar_tabla_prestamos_activos()
                
                # Actualizar combos
                self.combo_libro_prestar.configure(values=self.obtener_titulos_libros())
                self.combo_libro_reservar.configure(values=self.obtener_titulos_libros_sin_stock())
                self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
                # Actualizar tablas de reservas
                if hasattr(self, 'tree_libros_sin_stock'):
                    self.refrescar_tabla_libros_sin_stock()
                if hasattr(self, 'tree_reservas_pendientes'):
                    self.refrescar_tabla_reservas_pendientes()
                
                # Actualizar estadísticas
                self.actualizar_estadisticas()
        except Exception as e:
            messagebox.showerror("Error", f"Error al devolver préstamo: {str(e)}")
            import traceback
            print(traceback.format_exc())
    
    def reservar_libro(self):
        """Maneja la reserva de un libro (solo libros sin stock)"""
        seleccion = self.combo_libro_reservar.get()
        if not seleccion:
            messagebox.showerror("Error", "Seleccione un libro")
            return
        
        try:
            isbn = seleccion.split("(")[1].rstrip(")").strip()
        except:
            messagebox.showerror("Error", "Formato de libro inválido")
            return
        
        seleccion_usuario = self.combo_usuario_reservar.get()
        if not seleccion_usuario:
            messagebox.showerror("Error", "Seleccione un usuario")
            return
        
        # Extraer ID de usuario del formato "ID - Nombre"
        try:
            usuario_id = seleccion_usuario.split(" - ")[0].strip()
        except:
            messagebox.showerror("Error", "Formato de usuario inválido")
            return
        
        # Verificar que el libro realmente no tenga stock
        encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if encontrado and libro.stock > 0:
            messagebox.showwarning("Advertencia", 
                                 f"El libro '{libro.titulo}' tiene stock disponible ({libro.stock}). "
                                 "Solo se pueden reservar libros sin stock.")
            return
        
        resultado = self.gestor_prestamos.reservar_libro(isbn, usuario_id)
        messagebox.showinfo("Reserva", resultado)
        self.combo_libro_reservar.set("")
        self.combo_usuario_reservar.set("")
        # Actualizar combo de reservas y tablas
        self.combo_libro_reservar.configure(values=self.obtener_titulos_libros_sin_stock())
        if hasattr(self, 'tree_libros_sin_stock'):
            self.refrescar_tabla_libros_sin_stock()
        if hasattr(self, 'tree_reservas_pendientes'):
            self.refrescar_tabla_reservas_pendientes()
    
    def consultar_historial(self):
        """Consulta el historial de un usuario (Pila LIFO - último en entrar, primero en salir)"""
        seleccion_usuario = self.combo_usuario_historial.get()
        if not seleccion_usuario:
            messagebox.showerror("Error", "Seleccione un usuario")
            return
        
        # Extraer ID de usuario del formato "ID - Nombre"
        try:
            usuario_id = seleccion_usuario.split(" - ")[0].strip()
        except:
            messagebox.showerror("Error", "Formato de usuario inválido")
            return
        
        historial = self.gestor_prestamos.consultar_historial_usuario(usuario_id)
        if historial:
            texto = f"Historial de Préstamos - Usuario: {usuario_id}\n"
            texto += f"Estructura: Pila (LIFO - Last In First Out)\n"
            texto += f"El último préstamo aparece primero\n"
            texto += "="*70 + "\n\n"
            
            # Mostrar en orden LIFO (el último primero)
            # La pila ya está en orden LIFO cuando se convierte a lista
            for i, prestamo in enumerate(historial, 1):
                isbn = prestamo.get('isbn', '')
                fecha = prestamo.get('fecha', '')
                # Buscar información del libro
                encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
                titulo = libro.titulo if encontrado else "Libro no encontrado"
                
                texto += f"{i}. {titulo}\n"
                texto += f"   ISBN: {isbn} | Fecha: {fecha}\n"
                if i < len(historial):
                    texto += "\n"
            
            texto += "\n" + "="*70 + "\n"
            texto += f"Total de préstamos: {len(historial)}\n"
            texto += "Nota: Orden LIFO - El último préstamo realizado aparece primero"
            
            self.mostrar_reporte_ventana(f"Historial de Usuario: {usuario_id} (Pila LIFO)", texto)
        else:
            messagebox.showinfo("Historial", "No hay préstamos registrados para este usuario")
    
    def mostrar_reservas(self):
        """Muestra todas las reservas pendientes (Cola FIFO - primero en entrar, primero en salir)"""
        reservas = self.gestor_prestamos.listar_reservas()
        if reservas:
            texto = "Reservas Pendientes\n"
            texto += f"Estructura: Cola (FIFO - First In First Out)\n"
            texto += f"El primer usuario en reservar será el primero en recibir el libro\n"
            texto += "="*70 + "\n\n"
            
            for isbn, usuarios in reservas.items():
                encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
                titulo = libro.titulo if encontrado else "Libro no encontrado"
                texto += f"📚 {titulo}\n"
                texto += f"   ISBN: {isbn}\n"
                texto += f"   Usuarios en cola ({len(usuarios)}):\n"
                for i, user_id in enumerate(usuarios, 1):
                    texto += f"      {i}. {user_id} {'← PRÓXIMO' if i == 1 else ''}\n"
                texto += "\n"
            
            texto += "="*70 + "\n"
            texto += f"Total de libros con reservas: {len(reservas)}\n"
            texto += "Nota: Orden FIFO - El primer usuario en la lista recibirá el libro primero"
            
            self.mostrar_reporte_ventana("Reservas Pendientes (Cola FIFO)", texto)
        else:
            messagebox.showinfo("Reservas", "No hay reservas pendientes")
    
    def refrescar_combo_reservas(self):
        """Refresca el combo de libros para reservas (solo sin stock) y las tablas"""
        self.combo_libro_reservar.configure(values=self.obtener_titulos_libros_sin_stock())
        self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
        if hasattr(self, 'tree_libros_sin_stock'):
            self.refrescar_tabla_libros_sin_stock()
        if hasattr(self, 'tree_reservas_pendientes'):
            self.refrescar_tabla_reservas_pendientes()
    
    def buscar_libros(self):
        """Busca libros por título o autor"""
        texto = self.entry_buscar_libro.get()
        if not texto:
            self.refrescar_tabla_libros()
            return
        
        resultados = self.inventario.buscar_lineal_titulo_autor(texto)
        
        # Limpiar y mostrar resultados
        for item in self.tree_libros.get_children():
            self.tree_libros.delete(item)
        
        for libro in resultados:
            stock_display = f"{libro.stock} ✓" if libro.stock > 0 else "0 ✗"
            self.tree_libros.insert("", "end",
                                   values=(libro.isbn, libro.titulo, libro.autor,
                                          stock_display,
                                          f"${libro.valor_cop:,}",
                                          f"{libro.peso_kg}"))
    
    def buscar_libros_tiempo_real(self, event=None):
        """Búsqueda en tiempo real mientras se escribe"""
        self.buscar_libros()
    
    def mostrar_dialogo_crear_libro(self):
        """Muestra diálogo para crear nuevo libro"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("➕ Crear Nuevo Libro")
        dialog.geometry("550x650")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text="Nuevo Libro", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=20)
        
        # Formulario
        form_frame = ctk.CTkFrame(dialog, fg_color=COLORES["fondo_claro"])
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        campos = [
            ("ISBN:", "entry_isbn"),
            ("Título:", "entry_titulo"),
            ("Autor:", "entry_autor"),
            ("Peso (kg):", "entry_peso"),
            ("Valor (COP):", "entry_valor"),
            ("Categoría:", "entry_categoria"),
            ("Stock:", "entry_stock"),
        ]
        
        entries = {}
        for i, (label, key) in enumerate(campos):
            ctk.CTkLabel(form_frame, text=label, text_color=COLORES["texto_claro"]).grid(row=i, column=0, padx=20, pady=15, sticky="w")
            entry = ctk.CTkEntry(form_frame, width=300,
                               fg_color=COLORES["fondo_oscuro"],
                               border_color=COLORES["accento_principal"],
                               text_color=COLORES["texto_claro"])
            entry.grid(row=i, column=1, padx=20, pady=15)
            entries[key] = entry
        
        def guardar():
            try:
                exito, mensaje = self.gestor_libros.crear_libro(
                    isbn=entries["entry_isbn"].get(),
                    titulo=entries["entry_titulo"].get(),
                    autor=entries["entry_autor"].get(),
                    peso_kg=float(entries["entry_peso"].get().replace(",", ".")),
                    valor_cop=int(entries["entry_valor"].get()),
                    categoria=entries["entry_categoria"].get(),
                    stock=int(entries["entry_stock"].get())
                )
                messagebox.showinfo("Crear Libro", mensaje)
                if exito:
                    # Actualizar todas las tablas y combos
                    self.refrescar_tabla_libros()
                    if hasattr(self, 'tree_libros_prestamos'):
                        self.refrescar_tabla_libros_prestamos()
                    # Actualizar combos
                    self.combo_libro_prestar.configure(values=self.obtener_titulos_libros())
                    self.combo_libro_reservar.configure(values=self.obtener_titulos_libros_sin_stock())
                    self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
                    self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
                    # Actualizar combo de estantes si existe
                    if hasattr(self, 'combo_libro_estante'):
                        self.combo_libro_estante.configure(values=self.obtener_titulos_libros())
                    # Actualizar tablas de reservas
                    if hasattr(self, 'tree_libros_sin_stock'):
                        self.refrescar_tabla_libros_sin_stock()
                    if hasattr(self, 'tree_reservas_pendientes'):
                        self.refrescar_tabla_reservas_pendientes()
                    self.actualizar_estadisticas()
                    dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al crear libro: {str(e)}")
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        btn_guardar = ctk.CTkButton(btn_frame, text="Guardar", command=guardar,
                                   fg_color=COLORES["boton_exito"],
                                   width=120)
        btn_guardar.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    width=120)
        btn_cancelar.pack(side="left", padx=10)
    
    def modificar_libro_seleccionado(self):
        """Modifica el libro seleccionado en la tabla"""
        seleccion = self.tree_libros.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un libro para modificar")
            return
        
        item = self.tree_libros.item(seleccion[0])
        isbn = item['values'][0]
        
        encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
        if not encontrado:
            messagebox.showerror("Error", "Libro no encontrado")
            return
        
        # Crear diálogo de edición similar a crear pero con datos precargados
        dialog = ctk.CTkToplevel(self)
        dialog.title("✏️ Modificar Libro")
        dialog.geometry("550x650")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text="Modificar Libro", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=20)
        
        form_frame = ctk.CTkFrame(dialog, fg_color=COLORES["fondo_claro"])
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        campos = [
            ("ISBN:", "entry_isbn", libro.isbn),
            ("Título:", "entry_titulo", libro.titulo),
            ("Autor:", "entry_autor", libro.autor),
            ("Peso (kg):", "entry_peso", str(libro.peso_kg)),
            ("Valor (COP):", "entry_valor", str(libro.valor_cop)),
            ("Categoría:", "entry_categoria", libro.categoria),
            ("Stock:", "entry_stock", str(libro.stock)),
        ]
        
        entries = {}
        for i, (label, key, valor) in enumerate(campos):
            ctk.CTkLabel(form_frame, text=label, text_color=COLORES["texto_claro"]).grid(row=i, column=0, padx=20, pady=15, sticky="w")
            entry = ctk.CTkEntry(form_frame, width=300,
                               fg_color=COLORES["fondo_oscuro"],
                               border_color=COLORES["accento_principal"],
                               text_color=COLORES["texto_claro"])
            entry.insert(0, valor)
            if key == "entry_isbn":
                entry.configure(state="disabled")  # ISBN no se puede modificar
            entry.grid(row=i, column=1, padx=20, pady=15)
            entries[key] = entry
        
        def guardar():
            try:
                exito, mensaje = self.gestor_libros.modificar_libro(
                    isbn,
                    entries["entry_titulo"].get(),
                    entries["entry_autor"].get(),
                    float(entries["entry_peso"].get().replace(",", ".")),
                    int(entries["entry_valor"].get()),
                    entries["entry_categoria"].get(),
                    int(entries["entry_stock"].get())
                )
                messagebox.showinfo("Modificar Libro", mensaje)
                if exito:
                    self.refrescar_tabla_libros()
                    if hasattr(self, 'tree_libros_prestamos'):
                        self.refrescar_tabla_libros_prestamos()
                    # Actualizar combos
                    self.combo_libro_prestar.configure(values=self.obtener_titulos_libros())
                    self.combo_libro_reservar.configure(values=self.obtener_titulos_libros_sin_stock())
                    self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
                    self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
                    if hasattr(self, 'combo_libro_estante'):
                        self.combo_libro_estante.configure(values=self.obtener_titulos_libros())
                    # Actualizar tablas de reservas
                    if hasattr(self, 'tree_libros_sin_stock'):
                        self.refrescar_tabla_libros_sin_stock()
                    if hasattr(self, 'tree_reservas_pendientes'):
                        self.refrescar_tabla_reservas_pendientes()
                    self.actualizar_estadisticas()
                    dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al modificar libro: {str(e)}")
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        btn_guardar = ctk.CTkButton(btn_frame, text="Guardar", command=guardar,
                                   fg_color=COLORES["boton_primario"],
                                   width=120)
        btn_guardar.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    width=120)
        btn_cancelar.pack(side="left", padx=10)
    
    def eliminar_libro_seleccionado(self):
        """Elimina el libro seleccionado"""
        seleccion = self.tree_libros.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un libro para eliminar")
            return
        
        item = self.tree_libros.item(seleccion[0])
        isbn = item['values'][0]
        titulo = item['values'][1]
        
        if messagebox.askyesno("Confirmar Eliminación", 
                              f"¿Está seguro de eliminar '{titulo}'?"):
            exito, mensaje = self.gestor_libros.eliminar_libro(isbn)
            messagebox.showinfo("Eliminar Libro", mensaje)
            if exito:
                self.refrescar_tabla_libros()
                if hasattr(self, 'tree_libros_prestamos'):
                    self.refrescar_tabla_libros_prestamos()
                # Actualizar combos
                self.combo_libro_prestar.configure(values=self.obtener_titulos_libros())
                self.combo_libro_reservar.configure(values=self.obtener_titulos_libros_sin_stock())
                self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
                if hasattr(self, 'combo_libro_estante'):
                    self.combo_libro_estante.configure(values=self.obtener_titulos_libros())
                # Actualizar tablas de reservas
                if hasattr(self, 'tree_libros_sin_stock'):
                    self.refrescar_tabla_libros_sin_stock()
                if hasattr(self, 'tree_reservas_pendientes'):
                    self.refrescar_tabla_reservas_pendientes()
                self.actualizar_estadisticas()
    
    def mostrar_dialogo_crear_usuario(self):
        """Muestra diálogo para crear nuevo usuario"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("➕ Crear Nuevo Usuario")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text="Nuevo Usuario", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=15)
        
        form_frame = ctk.CTkFrame(dialog, fg_color=COLORES["fondo_claro"])
        form_frame.pack(fill="both", expand=True, padx=30, pady=15)
        
        ctk.CTkLabel(form_frame, text="ID Usuario:", text_color=COLORES["texto_claro"]).grid(row=0, column=0, padx=20, pady=15, sticky="w")
        entry_id = ctk.CTkEntry(form_frame, width=250,
                               fg_color=COLORES["fondo_oscuro"],
                               border_color=COLORES["accento_principal"],
                               text_color=COLORES["texto_claro"])
        entry_id.grid(row=0, column=1, padx=20, pady=15)
        
        ctk.CTkLabel(form_frame, text="Nombre:", text_color=COLORES["texto_claro"]).grid(row=1, column=0, padx=20, pady=15, sticky="w")
        entry_nombre = ctk.CTkEntry(form_frame, width=250,
                                   fg_color=COLORES["fondo_oscuro"],
                                   border_color=COLORES["accento_principal"],
                                   text_color=COLORES["texto_claro"])
        entry_nombre.grid(row=1, column=1, padx=20, pady=15)
        
        def guardar():
            exito, mensaje = self.gestor_usuarios.crear_usuario(
                entry_id.get(), entry_nombre.get()
            )
            messagebox.showinfo("Crear Usuario", mensaje)
            if exito:
                self.refrescar_tabla_usuarios()
                # Actualizar combobox de usuarios en préstamos, reservas e historial
                self.combo_usuario_prestar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
                self.actualizar_estadisticas()
                dialog.destroy()
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=15, padx=20)
        
        btn_guardar = ctk.CTkButton(btn_frame, text="✅ Crear Usuario", command=guardar,
                                   fg_color=COLORES["boton_exito"],
                                   hover_color="#5A7A1A",
                                   width=150,
                                   height=35,
                                   font=ctk.CTkFont(size=14, weight="bold"))
        btn_guardar.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="❌ Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    hover_color=COLORES["accento_principal"],
                                    width=150,
                                    height=35,
                                    font=ctk.CTkFont(size=14))
        btn_cancelar.pack(side="left", padx=10)
    
    def modificar_usuario_seleccionado(self):
        """Modifica el usuario seleccionado"""
        seleccion = self.tree_usuarios.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un usuario para modificar")
            return
        
        item = self.tree_usuarios.item(seleccion[0])
        usuario_id = item['values'][0]
        nombre_actual = item['values'][1]
        
        dialog = ctk.CTkInputDialog(text=f"Nuevo nombre para {usuario_id}:", 
                                   title="Modificar Usuario")
        nuevo_nombre = dialog.get_input()
        if nuevo_nombre:
            exito, mensaje = self.gestor_usuarios.modificar_usuario(usuario_id, nuevo_nombre)
            messagebox.showinfo("Modificar Usuario", mensaje)
            if exito:
                self.refrescar_tabla_usuarios()
                # Actualizar combobox de usuarios en préstamos, reservas e historial
                self.combo_usuario_prestar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
    
    def eliminar_usuario_seleccionado(self):
        """Elimina el usuario seleccionado"""
        seleccion = self.tree_usuarios.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un usuario para eliminar")
            return
        
        item = self.tree_usuarios.item(seleccion[0])
        usuario_id = item['values'][0]
        nombre = item['values'][1]
        
        if messagebox.askyesno("Confirmar Eliminación", 
                              f"¿Está seguro de eliminar a '{nombre}'?"):
            exito, mensaje = self.gestor_usuarios.eliminar_usuario(usuario_id)
            messagebox.showinfo("Eliminar Usuario", mensaje)
            if exito:
                self.refrescar_tabla_usuarios()
                # Actualizar combobox de usuarios en préstamos, reservas e historial
                self.combo_usuario_prestar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_reservar.configure(values=self.obtener_usuarios_para_combo())
                self.combo_usuario_historial.configure(values=self.obtener_usuarios_para_combo())
                self.actualizar_estadisticas()
    
    def mostrar_dialogo_crear_estante(self):
        """Muestra diálogo para crear nuevo estante"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("➕ Crear Nuevo Estante")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text="Nuevo Estante", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=15)
        
        form_frame = ctk.CTkFrame(dialog, fg_color=COLORES["fondo_claro"])
        form_frame.pack(fill="both", expand=True, padx=30, pady=15)
        
        ctk.CTkLabel(form_frame, text="ID Estante:", text_color=COLORES["texto_claro"]).grid(row=0, column=0, padx=20, pady=15, sticky="w")
        entry_id = ctk.CTkEntry(form_frame, width=250,
                               fg_color=COLORES["fondo_oscuro"],
                               border_color=COLORES["accento_principal"],
                               text_color=COLORES["texto_claro"])
        entry_id.grid(row=0, column=1, padx=20, pady=15)
        
        ctk.CTkLabel(form_frame, text="Capacidad (kg):", text_color=COLORES["texto_claro"]).grid(row=1, column=0, padx=20, pady=15, sticky="w")
        entry_capacidad = ctk.CTkEntry(form_frame, width=250,
                                      fg_color=COLORES["fondo_oscuro"],
                                      border_color=COLORES["accento_principal"],
                                      text_color=COLORES["texto_claro"])
        entry_capacidad.insert(0, "8.0")
        entry_capacidad.grid(row=1, column=1, padx=20, pady=15)
        
        def guardar():
            try:
                # Obtener y limpiar el ID del estante
                id_estante = entry_id.get().strip()
                if not id_estante:
                    messagebox.showerror("Error", "El ID del estante es obligatorio")
                    return
                
                # Obtener y validar la capacidad
                capacidad_str = entry_capacidad.get().strip()
                if not capacidad_str:
                    messagebox.showerror("Error", "La capacidad es obligatoria")
                    return
                
                try:
                    capacidad = float(capacidad_str.replace(",", "."))
                except ValueError:
                    messagebox.showerror("Error", "La capacidad debe ser un número válido")
                    return
                
                if capacidad <= 0:
                    messagebox.showerror("Error", "La capacidad debe ser mayor a 0")
                    return
                
                # Crear el estante
                exito, mensaje = self.gestor_estantes.crear_estante(id_estante, capacidad)
                messagebox.showinfo("Crear Estante", mensaje)
                if exito:
                    self.refrescar_tabla_estantes()
                    self.actualizar_estadisticas()
                    dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al crear estante: {str(e)}")
                import traceback
                print(traceback.format_exc())
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=15, padx=20)
        
        btn_guardar = ctk.CTkButton(btn_frame, text="✅ Crear Estante", command=guardar,
                                   fg_color=COLORES["boton_exito"],
                                   hover_color="#5A7A1A",
                                   width=150,
                                   height=35,
                                   font=ctk.CTkFont(size=14, weight="bold"))
        btn_guardar.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="❌ Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    hover_color=COLORES["accento_principal"],
                                    width=150,
                                    height=35,
                                    font=ctk.CTkFont(size=14))
        btn_cancelar.pack(side="left", padx=10)
    
    def modificar_estante_seleccionado(self):
        """Modifica el estante seleccionado"""
        seleccion = self.tree_estantes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un estante para modificar")
            return
        
        item = self.tree_estantes.item(seleccion[0])
        estante_id = item['values'][0]
        capacidad_actual = item['values'][1]
        
        dialog = ctk.CTkInputDialog(text=f"Nueva capacidad (actual: {capacidad_actual} kg):", 
                                   title="Modificar Estante")
        nueva_capacidad = dialog.get_input()
        if nueva_capacidad:
            try:
                capacidad = float(nueva_capacidad)
                exito, mensaje = self.gestor_estantes.modificar_estante(estante_id, capacidad)
                messagebox.showinfo("Modificar Estante", mensaje)
                if exito:
                    self.refrescar_tabla_estantes()
            except ValueError:
                messagebox.showerror("Error", "La capacidad debe ser un número válido")
    
    def asignar_libro_estante(self):
        """Asigna un libro a un estante"""
        seleccion = self.tree_estantes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un estante")
            return
        
        item = self.tree_estantes.item(seleccion[0])
        estante_id = item['values'][0]
        
        # Diálogo para seleccionar libro
        dialog = ctk.CTkToplevel(self)
        dialog.title("📦 Asignar Libro a Estante")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text=f"Asignar libro a estante: {estante_id}", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=20)
        
        ctk.CTkLabel(dialog, text="Seleccione un libro:", text_color=COLORES["texto_claro"]).pack(pady=10)
        
        combo_libro = ctk.CTkComboBox(dialog, 
                                     values=self.obtener_titulos_libros(),
                                     width=400,
                                     fg_color=COLORES["fondo_oscuro"],
                                     button_color=COLORES["accento_principal"])
        combo_libro.pack(pady=10, padx=20)
        
        def asignar():
            seleccion_libro = combo_libro.get()
            if not seleccion_libro:
                messagebox.showerror("Error", "Seleccione un libro")
                return
            
            try:
                # Extraer ISBN del formato "Título (ISBN)"
                isbn = None
                if "(" in seleccion_libro and ")" in seleccion_libro:
                    # Formato: "Título (ISBN)"
                    partes = seleccion_libro.split("(")
                    if len(partes) > 1:
                        isbn = partes[1].rstrip(")").strip()
                
                if not isbn:
                    # Si no se pudo extraer, buscar por título
                    resultados = self.inventario.buscar_lineal_titulo_autor(seleccion_libro)
                    if resultados and len(resultados) > 0:
                        isbn = resultados[0].isbn
                    else:
                        messagebox.showerror("Error", f"No se pudo encontrar el libro: {seleccion_libro}")
                        return
                
                # Verificar que el ISBN existe
                encontrado, _, libro = self.inventario.buscar_por_isbn_binaria(isbn)
                if not encontrado:
                    messagebox.showerror("Error", f"Libro con ISBN {isbn} no encontrado en el inventario")
                    return
                
                exito, mensaje = self.gestor_estantes.asignar_libro(estante_id, isbn)
                messagebox.showinfo("Asignar Libro", mensaje)
                if exito:
                    self.refrescar_tabla_estantes()
                    self.actualizar_estadisticas()
                    dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al asignar libro: {str(e)}")
                import traceback
                print(traceback.format_exc())
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        btn_asignar = ctk.CTkButton(btn_frame, text="✅ Asignar Libro", command=asignar,
                                   fg_color=COLORES["boton_exito"],
                                   hover_color="#5A7A1A",
                                   width=150,
                                   height=35,
                                   font=ctk.CTkFont(size=14, weight="bold"))
        btn_asignar.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="❌ Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    hover_color=COLORES["accento_principal"],
                                    width=150,
                                    height=35,
                                    font=ctk.CTkFont(size=14))
        btn_cancelar.pack(side="left", padx=10)
    
    def remover_libro_estante(self):
        """Remueve un libro de un estante"""
        seleccion = self.tree_estantes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un estante")
            return
        
        item = self.tree_estantes.item(seleccion[0])
        estante_id = item['values'][0]
        
        estante = self.gestor_estantes.buscar_estante(estante_id)
        if not estante or not estante.libros_asignados:
            messagebox.showinfo("Info", "El estante no tiene libros asignados")
            return
        
        # Diálogo para seleccionar libro a remover
        dialog = ctk.CTkToplevel(self)
        dialog.title("📤 Remover Libro de Estante")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text=f"Remover libro del estante: {estante_id}", 
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=20)
        
        ctk.CTkLabel(dialog, text="Seleccione un libro:", text_color=COLORES["texto_claro"]).pack(pady=10)
        
        libros_en_estante = [f"{libro.titulo} ({libro.isbn})" for libro in estante.libros_asignados]
        combo_libro = ctk.CTkComboBox(dialog, 
                                     values=libros_en_estante,
                                     width=400,
                                     fg_color=COLORES["fondo_oscuro"],
                                     button_color=COLORES["accento_principal"])
        combo_libro.pack(pady=10, padx=20)
        
        def remover():
            seleccion_libro = combo_libro.get()
            if not seleccion_libro:
                messagebox.showerror("Error", "Seleccione un libro")
                return
            
            try:
                isbn = seleccion_libro.split("(")[1].rstrip(")")
                exito, mensaje = self.gestor_estantes.remover_libro(estante_id, isbn)
                messagebox.showinfo("Remover Libro", mensaje)
                if exito:
                    self.refrescar_tabla_estantes()
                    dialog.destroy()
            except:
                messagebox.showerror("Error", "Formato de libro inválido")
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        btn_remover = ctk.CTkButton(btn_frame, text="Remover", command=remover,
                                   fg_color=COLORES["advertencia"],
                                   width=120)
        btn_remover.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    width=120)
        btn_cancelar.pack(side="left", padx=10)
    
    def eliminar_estante_seleccionado(self):
        """Elimina el estante seleccionado"""
        seleccion = self.tree_estantes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un estante para eliminar")
            return
        
        try:
            item = self.tree_estantes.item(seleccion[0])
            if not item or 'values' not in item or len(item['values']) == 0:
                messagebox.showerror("Error", "No se pudo obtener la información del estante")
                return
            
            estante_id = item['values'][0]
            if not estante_id:
                messagebox.showerror("Error", "ID del estante no válido")
                return
            
            # Limpiar el ID por si tiene espacios
            estante_id = str(estante_id).strip()
            
            if messagebox.askyesno("Confirmar Eliminación", 
                                  f"¿Está seguro de eliminar el estante '{estante_id}'?"):
                exito, mensaje = self.gestor_estantes.eliminar_estante(estante_id)
                messagebox.showinfo("Eliminar Estante", mensaje)
                if exito:
                    self.refrescar_tabla_estantes()
                    self.actualizar_estadisticas()
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar estante: {str(e)}")
            import traceback
            print(traceback.format_exc())
    
    def generar_reporte_global(self):
        """Genera reporte global ordenado por valor usando Merge Sort y lo guarda en archivo"""
        try:
            libros_ordenados = self.reportes.reporte_global_ordenado_valor()
            texto = "Reporte Global - Ordenado por Valor (Merge Sort)\n"
            texto += "Algoritmo: Merge Sort (Ordenamiento por Mezcla)\n"
            texto += "="*70 + "\n\n"
            
            if libros_ordenados:
                texto += f"Total de libros: {len(libros_ordenados)}\n"
                texto += "Libros ordenados por valor (descendente):\n\n"
                for i, libro in enumerate(libros_ordenados, 1):
                    texto += f"{i}. {libro.titulo}\n"
                    texto += f"   ISBN: {libro.isbn} | Autor: {libro.autor}\n"
                    texto += f"   Valor: ${libro.valor_cop:,} COP | Peso: {libro.peso_kg} kg\n\n"
            else:
                texto += "No hay libros en el inventario.\n"
            
            # Guardar reporte en archivo
            exito = self.reportes.guardar_reporte_global_archivo()
            if exito:
                texto += "\n" + "="*70 + "\n"
                texto += "✓ Reporte guardado en: data/reporte_global_ordenado.txt\n"
            
            self.mostrar_reporte_ventana("Reporte Global - Merge Sort", texto)
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}\n\nDetalles: {type(e).__name__}")
            import traceback
            print(traceback.format_exc())
    
    def reporte_valor_autor(self):
        """Genera reporte de valor total por autor"""
        # Diálogo con combobox de autores
        dialog = ctk.CTkToplevel(self)
        dialog.title("Valor Total por Autor (Recursión Pila)")
        dialog.geometry("450x200")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text="Seleccione un autor:", 
                    font=ctk.CTkFont(size=16, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=20)
        
        autores = self.obtener_autores_unicos()
        combo_autor = ctk.CTkComboBox(dialog, 
                                      values=autores,
                                      width=400,
                                      fg_color=COLORES["fondo_oscuro"],
                                      button_color=COLORES["accento_principal"])
        combo_autor.pack(pady=10, padx=20)
        
        def generar():
            autor = combo_autor.get()
            if not autor:
                messagebox.showerror("Error", "Seleccione un autor")
                return
            
            try:
                valor = self.reportes.valor_total_autor_recursion_pila(autor)
                libros_autor = self.reportes.obtener_libros_por_autor(autor)
                texto = f"Valor Total de Libros - {autor}\n"
                texto += f"Algoritmo: Recursión Pila (LIFO)\n"
                texto += "="*70 + "\n\n"
                texto += f"Total de libros encontrados: {len(libros_autor)}\n"
                texto += f"Valor total: ${valor:,} COP\n\n"
                texto += "Libros del autor:\n"
                for libro in libros_autor:
                    texto += f"- {libro.titulo} (${libro.valor_cop:,})\n"
                
                dialog.destroy()  # Cerrar diálogo de selección
                self.mostrar_reporte_ventana(f"Valor Total - {autor} (Recursión Pila)", texto)
            except Exception as e:
                messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
                import traceback
                print(traceback.format_exc())
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        btn_generar = ctk.CTkButton(btn_frame, text="Generar Reporte", command=generar,
                                   fg_color=COLORES["boton_exito"],
                                   width=150)
        btn_generar.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    width=150)
        btn_cancelar.pack(side="left", padx=10)
    
    def reporte_peso_autor(self):
        """Genera reporte de peso promedio por autor"""
        # Diálogo con combobox de autores
        dialog = ctk.CTkToplevel(self)
        dialog.title("Peso Promedio por Autor (Recursión Cola)")
        dialog.geometry("450x200")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        ctk.CTkLabel(dialog, text="Seleccione un autor:", 
                    font=ctk.CTkFont(size=16, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=20)
        
        autores = self.obtener_autores_unicos()
        combo_autor = ctk.CTkComboBox(dialog, 
                                      values=autores,
                                      width=400,
                                      fg_color=COLORES["fondo_oscuro"],
                                      button_color=COLORES["accento_principal"])
        combo_autor.pack(pady=10, padx=20)
        
        def generar():
            autor = combo_autor.get()
            if not autor:
                messagebox.showerror("Error", "Seleccione un autor")
                return
            
            try:
                # Capturar output de la recursión
                old_stdout = sys.stdout
                sys.stdout = buffer = io.StringIO()
                
                peso_promedio = self.reportes.peso_promedio_autor_recursion_cola(autor)
                
                sys.stdout = old_stdout
                trazas = buffer.getvalue()
                
                libros_autor = self.reportes.obtener_libros_por_autor(autor)
                texto = f"Peso Promedio de Libros - {autor}\n"
                texto += f"Algoritmo: Recursión Cola (FIFO)\n"
                texto += "="*70 + "\n\n"
                texto += f"Total de libros encontrados: {len(libros_autor)}\n"
                texto += f"Peso promedio: {peso_promedio:.2f} kg\n\n"
                texto += "Trazas de ejecución (Recursión Cola):\n"
                texto += "-"*70 + "\n"
                texto += trazas + "\n"
                texto += "-"*70 + "\n\n"
                texto += "Libros del autor:\n"
                for libro in libros_autor:
                    texto += f"- {libro.titulo} ({libro.peso_kg} kg)\n"
                
                dialog.destroy()  # Cerrar diálogo de selección
                self.mostrar_reporte_ventana(f"Peso Promedio - {autor} (Recursión Cola)", texto)
            except Exception as e:
                messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
                import traceback
                print(traceback.format_exc())
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        btn_generar = ctk.CTkButton(btn_frame, text="Generar Reporte", command=generar,
                                   fg_color=COLORES["boton_exito"],
                                   width=150)
        btn_generar.pack(side="left", padx=10)
        
        btn_cancelar = ctk.CTkButton(btn_frame, text="Cancelar", command=dialog.destroy,
                                    fg_color=COLORES["boton_secundario"],
                                    width=150)
        btn_cancelar.pack(side="left", padx=10)
    
    def reporte_fuerza_bruta(self):
        """Genera reporte de fuerza bruta"""
        try:
            combinaciones = fuerza_bruta_riesgo(self.inventario.general)
            texto = "Fuerza Bruta - Combinaciones de Riesgo (>8kg)\n"
            texto += "Algoritmo: Fuerza Bruta (Búsqueda Exhaustiva)\n"
            texto += "="*70 + "\n\n"
            texto += f"Total de combinaciones encontradas: {len(combinaciones)}\n\n"
            
            if combinaciones:
                texto += "Combinaciones de 4 libros que superan 8 kg:\n"
                texto += "-"*70 + "\n"
                for i, combo in enumerate(combinaciones[:20], 1):  # Mostrar primeras 20
                    peso_total = sum(libro.peso_kg for libro in combo)
                    texto += f"\n{i}. Peso total: {peso_total:.2f} kg\n"
                    for libro in combo:
                        texto += f"   - {libro.titulo} ({libro.peso_kg} kg)\n"
                if len(combinaciones) > 20:
                    texto += f"\n... y {len(combinaciones) - 20} combinaciones más\n"
            else:
                texto += "No se encontraron combinaciones de 4 libros que superen 8 kg.\n"
            
            self.mostrar_reporte_ventana("Fuerza Bruta - Combinaciones de Riesgo", texto)
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}\n\nDetalles: {type(e).__name__}")
            import traceback
            print(traceback.format_exc())
    
    def reporte_backtracking(self):
        """Genera reporte de backtracking"""
        try:
            mejor_combinacion, valor, peso = backtracking_estanteria_optima(
                self.inventario.general, 8.0
            )
            texto = "Backtracking - Combinación Óptima\n"
            texto += "Algoritmo: Backtracking (Problema de la Mochila 0/1)\n"
            texto += "="*70 + "\n\n"
            
            if mejor_combinacion:
                texto += f"Mejor combinación encontrada:\n\n"
                texto += f"Valor total: ${valor:,} COP\n"
                texto += f"Peso total: {peso:.2f} kg\n"
                texto += f"Peso máximo permitido: 8.0 kg\n"
                texto += f"Espacio utilizado: {(peso/8.0)*100:.1f}%\n"
                texto += f"Cantidad de libros: {len(mejor_combinacion)}\n\n"
                texto += "Libros incluidos:\n"
                texto += "-"*70 + "\n"
                for libro in mejor_combinacion:
                    texto += f"- {libro.titulo}\n"
                    texto += f"  ISBN: {libro.isbn}\n"
                    texto += f"  Valor: ${libro.valor_cop:,} | Peso: {libro.peso_kg} kg\n\n"
            else:
                texto += "No se encontró combinación válida.\n"
            
            self.mostrar_reporte_ventana("Backtracking - Combinación Óptima", texto)
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}\n\nDetalles: {type(e).__name__}")
            import traceback
            print(traceback.format_exc())
    
    def mostrar_reporte_ventana(self, titulo, contenido):
        """Muestra un reporte en una ventana emergente con scroll"""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"📊 {titulo}")
        dialog.geometry("1000x700")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=COLORES["fondo_medio"])
        
        # Frame principal
        main_frame = ctk.CTkFrame(dialog, fg_color=COLORES["fondo_claro"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(main_frame, text=titulo, 
                    font=ctk.CTkFont(size=20, weight="bold"),
                    text_color=COLORES["texto_claro"]).pack(pady=15)
        
        # Área de texto con scroll
        texto_frame = ctk.CTkFrame(main_frame, fg_color=COLORES["fondo_oscuro"])
        texto_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        texto_reporte = ctk.CTkTextbox(texto_frame,
                                       fg_color=COLORES["fondo_oscuro"],
                                       text_color=COLORES["texto_claro"],
                                       font=ctk.CTkFont(size=12, family="Consolas"),
                                       wrap="word")
        texto_reporte.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Insertar contenido
        texto_reporte.insert("1.0", contenido)
        texto_reporte.configure(state="disabled")  # Solo lectura
        
        # Botón cerrar
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(pady=15)
        
        btn_cerrar = ctk.CTkButton(btn_frame, text="❌ Cerrar", 
                                   command=dialog.destroy,
                                   fg_color=COLORES["boton_secundario"],
                                   width=150,
                                   height=40,
                                   font=ctk.CTkFont(size=14, weight="bold"))
        btn_cerrar.pack()
    
    def mostrar_reporte(self, titulo, contenido):
        """Muestra un reporte en una ventana emergente (método legacy - redirige a mostrar_reporte_ventana)"""
        self.mostrar_reporte_ventana(titulo, contenido)

if __name__ == "__main__":
    app = BibliotecaApp()
    app.mainloop()

