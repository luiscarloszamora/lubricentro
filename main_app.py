import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
from database import DatabaseManager
from modules import (
    VentasManager,
    ProductosManager,
    ServiciosManager,
    ClientesManager,
    AgendaManager,
    ReportesManager,
    AlmacenesManager,
    ProvedoresManager
)

class AutoCareDesktop:
    def __init__(self, user_data):
        self.user_data = user_data
        self.db = DatabaseManager()
        
        self.root = tk.Tk()
        self.root.title("AutoCare - Sistema de Gestión Automotriz")
        self.root.geometry("1600x1000")
        self.root.state('zoomed')
        
        # Colores profesionales mejorados
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#34495e',
            'accent': '#3498db',
            'accent_dark': '#2980b9',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'text_light': '#ffffff',
            'text_dark': '#2c3e50',
            'bg_light': '#ecf0f1',
            'bg_card': '#ffffff',
            'border': '#bdc3c7',
            'sidebar': '#34495e',
            'info': '#17a2b8',
            'light': '#f8f9fa'
        }
        
        # Inicializar módulos
        self.ventas_manager = VentasManager(self.db, self.colors)
        self.productos_manager = ProductosManager(self.db, self.colors)
        self.servicios_manager = ServiciosManager(self.db, self.colors)
        self.clientes_manager = ClientesManager(self.db, self.colors)
        self.agenda_manager = AgendaManager(self.db, self.colors)
        self.reportes_manager = ReportesManager(self.db, self.colors)
        self.almacenes_manager = AlmacenesManager(self.db, self.colors)
        self.provedores_manager = ProvedoresManager(self.db, self.colors)
        # Variables de estado
        self.cliente_actual = None
        self.servicio_seleccionado = None
        
        # Configurar estilo
        self.configurar_estilo()
        
        # Crear interfaz principal
        self.crear_interfaz_principal()
        
        # Mostrar dashboard por defecto
        self.mostrar_dashboard()
        
    def configurar_estilo(self):
        """Configura el estilo profesional mejorado"""
        self.root.configure(bg=self.colors['bg_light'])
        
        style = ttk.Style()
        style.theme_use('clam')
        
        # Estilo para botones principales
        style.configure('Primary.TButton',
                       background=self.colors['accent'],
                       foreground=self.colors['text_light'],
                       font=('Segoe UI', 10, 'bold'),
                       borderwidth=1,
                       focuscolor='none',
                       padding=(20, 8))
        
        style.map('Primary.TButton',
                 background=[('active', self.colors['accent_dark']),
                            ('pressed', self.colors['accent_dark'])])
        
        # Estilo para botones de éxito
        style.configure('Success.TButton',
                       background=self.colors['success'],
                       foreground=self.colors['text_light'],
                       font=('Segoe UI', 10, 'bold'),
                       padding=(15, 8))
        
        # Estilo para botones de peligro
        style.configure('Danger.TButton',
                       background=self.colors['danger'],
                       foreground=self.colors['text_light'],
                       font=('Segoe UI', 10, 'bold'),
                       padding=(15, 8))
        
    def crear_interfaz_principal(self):
        """Crea la interfaz principal"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.colors['bg_light'])
        main_frame.pack(fill="both", expand=True)
        
        # Barra superior
        self.crear_toolbar(main_frame)
        
        # Contenedor para sidebar y contenido
        content_container = tk.Frame(main_frame, bg=self.colors['bg_light'])
        content_container.pack(fill="both", expand=True)
        
        # Sidebar
        self.crear_sidebar(content_container)
        
        # Área de contenido
        self.crear_area_contenido(content_container)
        
        # Barra de estado
        self.crear_barra_estado(main_frame)
        
    def crear_toolbar(self, parent):
        """Crea la barra superior mejorada"""
        toolbar = tk.Frame(parent, bg=self.colors['primary'], height=60)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)
        
        # Logo y título
        title_frame = tk.Frame(toolbar, bg=self.colors['primary'])
        title_frame.pack(side="left", padx=20, pady=15)
        
        logo_label = tk.Label(title_frame, text="🚗", bg=self.colors['primary'],
                             fg=self.colors['text_light'], font=('Segoe UI', 20))
        logo_label.pack(side="left", padx=(0, 10))
        
        title_label = tk.Label(title_frame, text="AUTOCARE PRO",
                              bg=self.colors['primary'], fg=self.colors['text_light'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(side="left")
        
        # Información del usuario y controles
        user_frame = tk.Frame(toolbar, bg=self.colors['primary'])
        user_frame.pack(side="right", padx=20, pady=15)
        
        # Hora actual
        hora_label = tk.Label(user_frame, text=datetime.now().strftime('%H:%M'),
                             bg=self.colors['primary'], fg=self.colors['text_light'],
                             font=('Segoe UI', 12, 'bold'))
        hora_label.pack(side="left", padx=(0, 20))
        
        user_info = tk.Label(user_frame, 
                            text=f"👤 {self.user_data['nombre']} ({self.user_data['tipo'].title()})",
                            bg=self.colors['primary'], fg=self.colors['text_light'],
                            font=('Segoe UI', 10))
        user_info.pack(side="left", padx=(0, 15))
        
        logout_btn = tk.Button(user_frame, text="🚪 Cerrar Sesión",
                              bg=self.colors['danger'], fg=self.colors['text_light'],
                              font=('Segoe UI', 9, 'bold'), border=0,
                              padx=15, pady=8, cursor="hand2",
                              command=self.cerrar_sesion)
        logout_btn.pack(side="left")
        
    def crear_sidebar(self, parent):
        """Crea el sidebar de navegación mejorado"""
        sidebar = tk.Frame(parent, bg=self.colors['sidebar'], width=250)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Título del sidebar con icono
        nav_header = tk.Frame(sidebar, bg=self.colors['sidebar'])
        nav_header.pack(fill="x", pady=(20, 30))
        

        
        # Botones de navegación según tipo de usuario
        if self.user_data['tipo'] == 'administrador':
            nav_buttons = [
                ("🏠 Dashboard", self.mostrar_dashboard),
                ("💰 Ventas", self.mostrar_ventas),
                ("📦 Productos", self.mostrar_productos),
                ("🔧 Servicios", self.mostrar_servicios),
                ("👥 Clientes", self.mostrar_clientes),
                ("📅 Agenda", self.mostrar_agenda),
                ("📊 Reportes", self.mostrar_reportes),
                ("🏬 Almacenes", self.mostrar_almacenes),
                ("🛒 Proveedores", self.mostrar_proveedores)
            ]

        for text, command in nav_buttons:
            btn = tk.Button(sidebar, text=text,
                           bg=self.colors['sidebar'], fg=self.colors['text_light'],
                           font=('Segoe UI', 11), border=0, relief="flat",
                           padx=20, pady=12, cursor="hand2",
                           anchor="w", width=20,
                           command=command)
            btn.pack(fill="x", padx=10, pady=2)
            
            # Efecto hover mejorado
            def on_enter(e, button=btn):
                button.config(bg=self.colors['accent'], font=('Segoe UI', 11, 'bold'))
            def on_leave(e, button=btn):
                button.config(bg=self.colors['sidebar'], font=('Segoe UI', 11))
            
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
        
    def crear_area_contenido(self, parent):
        """Crea el área de contenido con scroll vertical y horizontal """
        self.content_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        self.content_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Canvas para scroll con estilo mejorado
        self.canvas = tk.Canvas(self.content_frame, bg=self.colors['bg_light'],
                            highlightthickness=0, bd=0)

        # Scrollbars vertical y horizontal
        self.scrollbar_y = ttk.Scrollbar(self.content_frame, orient="vertical",
                                     command=self.canvas.yview)
        self.scrollbar_x = ttk.Scrollbar(self.content_frame, orient="horizontal",
                                     command=self.canvas.xview)

        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors['bg_light'])

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        # Configurar scrollbars
        self.canvas.configure(yscrollcommand=self.scrollbar_y.set,
                          xscrollcommand=self.scrollbar_x.set)

        # Posicionar elementos
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar_y.pack(side="right", fill="y")
        self.scrollbar_x.pack(side="bottom", fill="x")

        # Configurar scroll con rueda del mouse (vertical)
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # Configurar scroll con Shift + rueda del mouse (horizontal)
        def _on_shift_mousewheel(event):
            self.canvas.xview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas.bind_all("<Shift-MouseWheel>", _on_shift_mousewheel)

        
    def crear_barra_estado(self, parent):
        """Crea la barra de estado mejorada"""
        status_bar = tk.Frame(parent, bg=self.colors['secondary'], height=30)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        
        status_left = tk.Label(status_bar, text="🟢 Sistema en línea",
                              bg=self.colors['secondary'], fg=self.colors['text_light'],
                              font=('Segoe UI', 9))
        status_left.pack(side="left", padx=20, pady=5)
        
        status_center = tk.Label(status_bar, text=f"📅 {datetime.now().strftime('%A, %d de %B %Y')}",
                                bg=self.colors['secondary'], fg=self.colors['text_light'],
                                font=('Segoe UI', 9))
        status_center.pack(pady=5)
        
        status_right = tk.Label(status_bar, text=f"🕐 Última actualización: {datetime.now().strftime('%H:%M:%S')}",
                               bg=self.colors['secondary'], fg=self.colors['text_light'],
                               font=('Segoe UI', 9))
        status_right.pack(side="right", padx=20, pady=5)
        
    def limpiar_contenido(self):
        """Limpia el área de contenido"""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
    
    # === DASHBOARDS ===
    def mostrar_dashboard(self):
        """Muestra el dashboard según el tipo de usuario"""
        self.limpiar_contenido()
        
        if self.user_data['tipo'] == 'administrador':
            self.mostrar_dashboard_admin()
        else:
            self.mostrar_dashboard_cliente()
            
    def mostrar_dashboard_admin(self):
        """Dashboard mejorado para administradores"""
        # Título
        title_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_light'])
        title_frame.pack(fill="x", pady=(0, 30))
        
        title_label = tk.Label(title_frame, text="📊 DASHBOARD ADMINISTRATIVO",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(side="left")
        
        date_label = tk.Label(title_frame, text=datetime.now().strftime('%d de %B, %Y'),
                             bg=self.colors['bg_light'], fg=self.colors['secondary'],
                             font=('Segoe UI', 12))
        date_label.pack(side="right")
        
        # Obtener estadísticas
        stats_data = self.obtener_estadisticas()
        
        # Tarjetas de estadísticas mejoradas
        stats_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_light'])
        stats_frame.pack(fill="x", pady=(0, 30))
        
        stats = [
            ("💰 Ventas del Día", f"₡{stats_data['ventas_dia']:,}", self.colors['success'], "📈"),
            ("📅 Citas Programadas", str(stats_data['citas_programadas']), self.colors['accent'], "⏰"),
            ("👥 Clientes Activos", str(stats_data['clientes_activos']), self.colors['info'], "✅"),
            ("⚠️ Stock Bajo", str(stats_data['productos_bajo_stock']), self.colors['danger'], "📦")
        ]
        
        for i, (titulo, valor, color, icono) in enumerate(stats):
            card = self.crear_tarjeta_estadistica(stats_frame, titulo, valor, color, icono, i)
            
        # Acciones rápidas mejoradas
        self.crear_acciones_rapidas_admin()
        
        # Citas del día
        self.mostrar_citas_del_dia()
        
        # Productos con stock bajo
        self.mostrar_alertas_stock()
        

    # === FUNCIONES DE DATOS ===
    def obtener_estadisticas(self):
        """Obtiene estadísticas del dashboard"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Ventas del día
            cursor.execute('''
                SELECT COALESCE(SUM(total), 0) FROM ventas 
                WHERE DATE(fecha_venta) = DATE('now')
            ''')
            ventas_dia = cursor.fetchone()[0]
            
            # Citas programadas
            cursor.execute('''
                SELECT COUNT(*) FROM citas 
                WHERE DATE(fecha_cita) >= DATE('now') AND estado IN ('programada', 'confirmada')
            ''')
            citas_programadas = cursor.fetchone()[0]
            
            # Clientes activos
            cursor.execute('SELECT COUNT(*) FROM clientes WHERE activo = 1')
            clientes_activos = cursor.fetchone()[0]
            
            # Productos bajo stock
            cursor.execute('SELECT COUNT(*) FROM productos WHERE stock <= stock_minimo AND activo = 1')
            productos_bajo_stock = cursor.fetchone()[0]
            
            return {
                'ventas_dia': ventas_dia,
                'citas_programadas': citas_programadas,
                'clientes_activos': clientes_activos,
                'productos_bajo_stock': productos_bajo_stock
            }
        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {
                'ventas_dia': 0,
                'citas_programadas': 0,
                'clientes_activos': 0,
                'productos_bajo_stock': 0
            }
        finally:
            conn.close()
    
    def crear_tarjeta_estadistica(self, parent, titulo, valor, color, icono, index):
        """Crea una tarjeta de estadística mejorada"""
        card = tk.Frame(parent, bg=self.colors['bg_card'], 
                       relief="solid", bd=1, width=280, height=140)
        card.grid(row=0, column=index, padx=15, pady=10, sticky="ew")
        card.pack_propagate(False)
        
        parent.grid_columnconfigure(index, weight=1)
        
        # Header con color
        header = tk.Frame(card, bg=color, height=40)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        icono_label = tk.Label(header, text=icono, bg=color, fg=self.colors['text_light'],
                              font=('Segoe UI', 16))
        icono_label.pack(side="left", padx=15, pady=10)
        
        # Contenido
        content = tk.Frame(card, bg=self.colors['bg_card'])
        content.pack(fill="both", expand=True)
        
        valor_label = tk.Label(content, text=valor, bg=self.colors['bg_card'],
                              fg=color, font=('Segoe UI', 28, 'bold'))
        valor_label.pack(pady=(15, 5))
        
        titulo_label = tk.Label(content, text=titulo.replace('📊 ', '').replace('💰 ', '').replace('📅 ', '').replace('👥 ', '').replace('⚠️ ', ''),
                               bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                               font=('Segoe UI', 10, 'bold'))
        titulo_label.pack()
        
        return card

    def crear_acciones_rapidas_admin(self):
        """Crea las acciones rápidas mejoradas para administrador"""
        actions_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_light'])
        actions_frame.pack(fill="x", pady=30)
        
        actions_title = tk.Label(actions_frame, text="🚀 ACCIONES RÁPIDAS",
                                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                                font=('Segoe UI', 16, 'bold'))
        actions_title.pack(anchor="w", pady=(0, 20))
        
        buttons_frame = tk.Frame(actions_frame, bg=self.colors['bg_light'])
        buttons_frame.pack(fill="x")
        
        admin_buttons = [
            ("💰 Nueva Venta", self.colors['success'], "💳", self.mostrar_ventas),
            ("📅 Agendar Cita", self.colors['accent'], "⏰", self.mostrar_agenda),
            ("👥 Nuevo Cliente", self.colors['info'], "➕", self.mostrar_clientes),
            ("📊 Ver Reportes", self.colors['primary'], "📈", self.mostrar_reportes)
        ]
        
        for i, (text, color, icono, command) in enumerate(admin_buttons):
            btn_card = tk.Frame(buttons_frame, bg=color, relief="solid", bd=0, cursor="hand2")
            btn_card.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
            
            btn = tk.Button(btn_card, text=f"{icono}\n{text}",
                           bg=color, fg=self.colors['text_light'],
                           font=('Segoe UI', 11, 'bold'), border=0,
                           padx=20, pady=15, cursor="hand2",
                           command=command)
            btn.pack(fill="both", expand=True)
            
            buttons_frame.grid_columnconfigure(i, weight=1)
            
            # Efecto hover
            def on_enter(e, card=btn_card, original_color=color):
                card.config(bg=self.colors['text_dark'])
            def on_leave(e, card=btn_card, original_color=color):
                card.config(bg=original_color)
            
            btn_card.bind("<Enter>", on_enter)
            btn_card.bind("<Leave>", on_leave)
    
    def mostrar_citas_del_dia(self):
        """Muestra las citas programadas para hoy"""
        citas_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_card'],
                              relief="solid", bd=1)
        citas_frame.pack(fill="x", pady=30)
        
        header_frame = tk.Frame(citas_frame, bg=self.colors['primary'])
        header_frame.pack(fill="x")
        
        citas_title = tk.Label(header_frame, text="📅 CITAS DE HOY",
                              bg=self.colors['primary'], fg=self.colors['text_light'],
                              font=('Segoe UI', 16, 'bold'))
        citas_title.pack(pady=15)
        
        content_frame = tk.Frame(citas_frame, bg=self.colors['bg_card'])
        content_frame.pack(fill="x", padx=20, pady=20)
        
        citas_hoy = self.obtener_citas_del_dia()
        
        if citas_hoy:
            for i, cita in enumerate(citas_hoy):
                cita_item = tk.Frame(content_frame, bg=self.colors['light'],
                                    relief="solid", bd=1, height=80)
                cita_item.pack(fill="x", pady=8)
                cita_item.pack_propagate(False)
                
                # Hora
                hora_frame = tk.Frame(cita_item, bg=self.colors['accent'], width=80)
                hora_frame.pack(side="left", fill="y")
                hora_frame.pack_propagate(False)
                
                hora_label = tk.Label(hora_frame, text=cita['hora'],
                                     bg=self.colors['accent'], fg=self.colors['text_light'],
                                     font=('Segoe UI', 16, 'bold'))
                hora_label.pack(expand=True)
                
                # Información
                info_frame = tk.Frame(cita_item, bg=self.colors['light'])
                info_frame.pack(side="left", fill="both", expand=True, padx=15)
                
                cliente_label = tk.Label(info_frame, text=f"👤 {cita['cliente']}",
                                        bg=self.colors['light'], fg=self.colors['text_dark'],
                                        font=('Segoe UI', 12, 'bold'))
                cliente_label.pack(anchor="w", pady=(10, 2))
                
                servicio_label = tk.Label(info_frame, text=f"🔧 {cita['servicio']}",
                                         bg=self.colors['light'], fg=self.colors['secondary'],
                                         font=('Segoe UI', 11))
                servicio_label.pack(anchor="w")
                
                # Estado
                estado_color = self.obtener_color_estado(cita['estado'])
                estado_label = tk.Label(cita_item, text=cita['estado'].upper(),
                                       bg=estado_color, fg=self.colors['text_light'],
                                       font=('Segoe UI', 10, 'bold'), padx=15, pady=10)
                estado_label.pack(side="right", padx=15, pady=15)
        else:
            no_citas_label = tk.Label(content_frame, text="📅 No hay citas programadas para hoy",
                                     bg=self.colors['bg_card'], fg=self.colors['secondary'],
                                     font=('Segoe UI', 14))
            no_citas_label.pack(pady=30)

    def obtener_citas_del_dia(self):
        """Obtiene las citas programadas para hoy"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT c.fecha_cita, cl.nombre, s.nombre, c.estado
                FROM citas c
                JOIN clientes cl ON c.cliente_id = cl.id
                JOIN servicios s ON c.servicio_id = s.id
                WHERE DATE(c.fecha_cita) = DATE('now')
                ORDER BY c.fecha_cita
            ''')
            
            citas = []
            for row in cursor.fetchall():
                fecha_hora = datetime.strptime(row[0], '%Y-%m-%d %H:%M:%S')
                citas.append({
                    'hora': fecha_hora.strftime('%H:%M'),
                    'cliente': row[1],
                    'servicio': row[2],
                    'estado': row[3].capitalize()
                })
            
            return citas
        except Exception as e:
            print(f"Error obteniendo citas del día: {e}")
            return []
        finally:
            conn.close()

    def obtener_productos_bajo_stock(self):
        """Obtiene productos con stock bajo"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT nombre, stock, stock_minimo 
                FROM productos 
                WHERE stock <= stock_minimo AND activo = 1
                ORDER BY stock ASC
                LIMIT 5
            ''')
            
            productos = []
            for row in cursor.fetchall():
                productos.append({
                    'nombre': row[0],
                    'stock': row[1],
                    'stock_minimo': row[2]
                })
            
            return productos
        except Exception as e:
            print(f"Error obteniendo productos bajo stock: {e}")
            return []
        finally:
            conn.close()

    def mostrar_alertas_stock(self):
        """Muestra alertas de productos con stock bajo"""
        alertas_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_card'],
                                relief="solid", bd=1)
        alertas_frame.pack(fill="x", pady=(0, 30))
        
        header_frame = tk.Frame(alertas_frame, bg=self.colors['danger'])
        header_frame.pack(fill="x")
        
        alertas_title = tk.Label(header_frame, text="⚠️ ALERTAS DE STOCK",
                                bg=self.colors['danger'], fg=self.colors['text_light'],
                                font=('Segoe UI', 16, 'bold'))
        alertas_title.pack(pady=15)
        
        content_frame = tk.Frame(alertas_frame, bg=self.colors['bg_card'])
        content_frame.pack(fill="x", padx=20, pady=20)
        
        productos_bajo_stock = self.obtener_productos_bajo_stock()
        
        if productos_bajo_stock:
            for producto in productos_bajo_stock:
                producto_item = tk.Frame(content_frame, bg=self.colors['light'],
                                        relief="solid", bd=1)
                producto_item.pack(fill="x", pady=5)
                
                tk.Label(producto_item, text=f"📦 {producto['nombre']}",
                        bg=self.colors['light'], fg=self.colors['text_dark'],
                        font=('Segoe UI', 11, 'bold')).pack(side="left", padx=15, pady=10)
                
                stock_label = tk.Label(producto_item, text=f"Stock: {producto['stock']} unidades",
                                      bg=self.colors['danger'], fg=self.colors['text_light'],
                                      font=('Segoe UI', 10, 'bold'), padx=10, pady=5)
                stock_label.pack(side="right", padx=15, pady=10)
        else:
            tk.Label(content_frame, text="✅ Todos los productos tienen stock suficiente",
                    bg=self.colors['bg_card'], fg=self.colors['success'],
                    font=('Segoe UI', 12, 'bold')).pack(pady=20)
    def obtener_info_cliente_completa(self):
        """Obtiene información completa del cliente actual"""
        # En un sistema real, obtendrías esto de la base de datos
        return {
            'proxima_cita': {
                'servicio': 'Cambio de aceite y filtros',
                'fecha': '15 de Septiembre, 2024',
                'hora': '10:30 AM',
                'tecnico': 'Juan Pérez'
            } if True else None,  # Simular que hay cita
            'vehiculo_principal': {
                'marca': 'Toyota',
                'modelo': 'Corolla',
                'año': '2020',
                'placa': 'ABC-123',
                'kilometraje': 45000,
                'proximo_mantenimiento': '15/12/2024'
            },
            'puntos_fidelidad': 750,
            'ultimos_servicios': [
                {'fecha': '20/08/2024', 'nombre': 'Cambio de aceite', 'costo': 15000},
                {'fecha': '15/07/2024', 'nombre': 'Revisión técnica', 'costo': 25000},
                {'fecha': '10/06/2024', 'nombre': 'Lavado completo', 'costo': 8000}
            ]
        }

    def obtener_servicios_activos(self):
        """Obtiene los servicios activos de la base de datos"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT nombre, descripcion, precio, duracion_estimada
                FROM servicios 
                WHERE activo = 1
                ORDER BY nombre
            ''')
            
            servicios = []
            for row in cursor.fetchall():
                servicios.append({
                    'nombre': row[0],
                    'descripcion': row[1],
                    'precio': row[2],
                    'duracion': row[3]
                })
            
            return servicios
        except Exception as e:
            print(f"Error obteniendo servicios: {e}")
            return []
        finally:
            conn.close()

    def obtener_citas_cliente(self):
        """Obtiene las citas del cliente actual"""
        # Simulación de datos
        return [
            {
                'id': 1,
                'fecha': '15/09/2024',
                'hora': '10:30',
                'servicio': 'Cambio de aceite y filtros',
                'tecnico': 'Juan Pérez',
                'estado': 'confirmada'
            }
        ]



    def obtener_historial_cliente_completo(self):
        """Obtiene el historial completo del cliente"""
        # Simulación de datos
        return [
            {
                'fecha': '20/08/2024',
                'servicio': 'Cambio de aceite y filtros',
                'descripcion': 'Cambio de aceite sintético 5W-30, filtro de aceite, filtro de aire',
                'costo': 15000,
                'tecnico': 'Juan Pérez',
                'estado': 'Completado'
            }
        ]

    def obtener_datos_cliente_completos(self):
        """Obtiene los datos completos del cliente"""
        return {
            'nombre': 'Juan Carlos Rodríguez Pérez',
            'cedula': '1-1234-5678',
            'telefono': '8888-9999',
            'email': 'juan.rodriguez@email.com',
            'direccion': 'San José, Escazú, 200m sur del Mall'
        }

    def obtener_estadisticas_cliente(self):
        """Obtiene estadísticas del cliente actual"""
        return {
            'fecha_registro': '15/01/2024',
            'total_servicios': 8,
            'total_gastado': 125000,
            'puntos': 750
        }

    def obtener_color_estado(self, estado):
        """Obtiene el color según el estado"""
        colores = {
            'Completado': self.colors['success'],
            'completada': self.colors['success'],
            'confirmada': self.colors['success'],
            'programada': self.colors['accent'],
            'cancelada': self.colors['danger'],
            'pendiente': self.colors['warning'],
            'En proceso': self.colors['info']
        }
        return colores.get(estado.lower(), self.colors['secondary'])

    # === FUNCIONES DE ACCIÓN ===
    def seleccionar_servicio_para_cita(self, servicio):
        """Selecciona un servicio para agendar cita"""
        self.servicio_seleccionado = servicio
        messagebox.showinfo("Servicio Seleccionado", 
                           f"Has seleccionado: {servicio['nombre']}\n"
                           f"Precio: ₡{servicio['precio']:,}\n\n"
                           "Función completa de agendado en desarrollo...")

    def modificar_cita_cliente(self, cita=None):
        """Modifica una cita del cliente"""
        messagebox.showinfo("Modificar Cita", 
                           "Función para modificar cita en desarrollo.\n"
                           "Pronto podrás cambiar fecha, hora y servicio.")

    def cancelar_cita_cliente(self, cita):
        """Cancela una cita del cliente"""
        respuesta = messagebox.askyesno("Cancelar Cita", 
                                       f"¿Estás seguro de cancelar la cita del {cita['fecha']} "
                                       f"para {cita['servicio']}?")
        if respuesta:
            messagebox.showinfo("Cita Cancelada", 
                               "Tu cita ha sido cancelada exitosamente.\n"
                               "Te enviaremos una confirmación por email.")


    # === FUNCIONES PARA ADMINISTRADORES ===
    def mostrar_ventas(self):
        """Muestra la gestión de ventas"""
        self.limpiar_contenido()
        self.ventas_manager.mostrar_interfaz(self.scrollable_frame)
        
    def mostrar_productos(self):
        """Muestra la gestión de productos"""
        self.limpiar_contenido()
        self.productos_manager.mostrar_interfaz(self.scrollable_frame)
        
    def mostrar_servicios(self):
        """Muestra la gestión de servicios"""
        self.limpiar_contenido()
        self.servicios_manager.mostrar_interfaz(self.scrollable_frame)
        
    def mostrar_clientes(self):
        """Muestra la gestión de clientes"""
        self.limpiar_contenido()
        self.clientes_manager.mostrar_interfaz(self.scrollable_frame)
        
    def mostrar_agenda(self):
        """Muestra la gestión de agenda"""
        self.limpiar_contenido()
        self.agenda_manager.mostrar_interfaz(self.scrollable_frame)
        
    def mostrar_reportes(self):
        """Muestra los reportes"""
        self.limpiar_contenido()
        self.reportes_manager.mostrar_interfaz(self.scrollable_frame)
    
    def mostrar_almacenes(self):
        """Muestra la gestión de almacenes"""
        self.limpiar_contenido()
        self.almacenes_manager.mostrar_interfaz(self.scrollable_frame)

    def mostrar_proveedores(self):
        """Muestra la gestión de proveedores"""
        self.limpiar_contenido()
        self.provedores_manager.mostrar_interfaz(self.scrollable_frame)

        

    def cerrar_sesion(self):
        """Cierra la sesión actual"""
        respuesta = messagebox.askyesno("Cerrar Sesión", 
                                       "¿Está seguro que desea cerrar sesión?")
        if respuesta:
            self.root.quit()

    def ejecutar(self):
        """Ejecuta la aplicación principal"""
        self.root.mainloop()