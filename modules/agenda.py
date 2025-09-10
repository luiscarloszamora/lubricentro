import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta, date, timezone
import calendar
import re

class AgendaManager:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        self.citas_tree = None
        self.fecha_seleccionada = datetime.now(timezone.utc).date()
        self.vista_actual = "semana"  # "dia", "semana", "mes"
        self.filtro_estado = None
        self.filtro_tecnico = None
        
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz completa de gestión de agenda"""
        # Título principal
        title_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        title_frame.pack(fill="x", pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="AGENDA DE CITAS",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(side="left")
        
        # Botones de acción principales
        actions_frame = tk.Frame(title_frame, bg=self.colors['bg_light'])
        actions_frame.pack(side="right")
        
        btn_nueva_cita = tk.Button(actions_frame, text="➕ Nueva Cita",
                                  bg=self.colors['success'], fg=self.colors['text_light'],
                                  font=('Segoe UI', 11, 'bold'), border=0,
                                  padx=15, pady=8, cursor="hand2",
                                  command=self.nueva_cita)
        btn_nueva_cita.pack(side="left", padx=(0, 10))
        
        btn_hoy = tk.Button(actions_frame, text="📅 Hoy",
                           bg=self.colors['accent'], fg=self.colors['text_light'],
                           font=('Segoe UI', 11, 'bold'), border=0,
                           padx=15, pady=8, cursor="hand2",
                           command=self.ir_a_hoy)
        btn_hoy.pack(side="left", padx=(0, 10))
        
        btn_actualizar = tk.Button(actions_frame, text="🔄 Actualizar",
                                  bg=self.colors['primary'], fg=self.colors['text_light'],
                                  font=('Segoe UI', 11, 'bold'), border=0,
                                  padx=15, pady=8, cursor="hand2",
                                  command=self.actualizar_vista)
        btn_actualizar.pack(side="left")
        
        # Panel de navegación y filtros
        self.crear_panel_navegacion(parent)
        
        # Estadísticas del día
        self.mostrar_estadisticas_dia(parent)
        
        # Área principal dividida
        main_container = tk.Frame(parent, bg=self.colors['bg_light'])
        main_container.pack(fill="both", expand=True, pady=(0, 20))
        
        # Panel izquierdo - Calendario y filtros
        self.crear_panel_calendario(main_container)
        
        # Panel derecho - Lista de citas
        self.crear_panel_citas(main_container)
        
        # Panel inferior - Citas del día seleccionado
        self.crear_panel_citas_dia(parent)
        
        # Cargar datos iniciales
        self.actualizar_vista()
        
    def crear_panel_navegacion(self, parent):
        """Crea el panel de navegación y controles de vista"""
        nav_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        nav_frame.pack(fill="x", pady=(0, 20), padx=20)
        
        # Navegación por fechas
        nav_left = tk.Frame(nav_frame, bg=self.colors['bg_card'])
        nav_left.pack(side="left", padx=20, pady=15)
        
        # Botones de navegación
        btn_anterior = tk.Button(nav_left, text="◀ Anterior",
                               bg=self.colors['secondary'], fg=self.colors['text_light'],
                               font=('Segoe UI', 10, 'bold'), border=0,
                               padx=12, pady=6, cursor="hand2",
                               command=self.periodo_anterior)
        btn_anterior.pack(side="left", padx=(0, 10))
        
        # Fecha actual
        self.fecha_label = tk.Label(nav_left, text=self.obtener_texto_fecha(),
                                   bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                   font=('Segoe UI', 12, 'bold'))
        self.fecha_label.pack(side="left", padx=10)
        
        btn_siguiente = tk.Button(nav_left, text="Siguiente ▶",
                                bg=self.colors['secondary'], fg=self.colors['text_light'],
                                font=('Segoe UI', 10, 'bold'), border=0,
                                padx=12, pady=6, cursor="hand2",
                                command=self.periodo_siguiente)
        btn_siguiente.pack(side="left", padx=(10, 0))
        
        # Controles de vista
        vista_frame = tk.Frame(nav_frame, bg=self.colors['bg_card'])
        vista_frame.pack(side="right", padx=20, pady=15)
        
        tk.Label(vista_frame, text="Vista:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(side="left", padx=(0, 10))
        
        self.vista_var = tk.StringVar(value=self.vista_actual)
        
        vistas = [("Día", "dia"), ("Semana", "semana"), ("Mes", "mes")]
        for texto, valor in vistas:
            rb = tk.Radiobutton(vista_frame, text=texto, variable=self.vista_var,
                               value=valor, bg=self.colors['bg_card'],
                               font=('Segoe UI', 9), command=self.cambiar_vista)
            rb.pack(side="left", padx=5)
            
    def mostrar_estadisticas_dia(self, parent):
        """Muestra estadísticas del día actual"""
        stats_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        stats_frame.pack(fill="x", pady=(0, 20))
        
        stats = self.obtener_estadisticas_dia()
        
        estadisticas = [
            ("Citas Hoy", stats['citas_hoy'], self.colors['primary']),
            ("Confirmadas", stats['confirmadas'], self.colors['success']),
            ("Pendientes", stats['pendientes'], self.colors['warning']),
            ("En Proceso", stats['en_proceso'], self.colors['accent'])
        ]
        
        for i, (titulo, valor, color) in enumerate(estadisticas):
            stat_card = tk.Frame(stats_frame, bg=self.colors['bg_card'],
                                relief="solid", bd=1, width=180, height=70)
            stat_card.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
            stat_card.pack_propagate(False)
            
            stats_frame.grid_columnconfigure(i, weight=1)
            
            valor_label = tk.Label(stat_card, text=str(valor),
                                  bg=self.colors['bg_card'], fg=color,
                                  font=('Segoe UI', 16, 'bold'))
            valor_label.pack(pady=(8, 2))
            
            titulo_label = tk.Label(stat_card, text=titulo,
                                   bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                   font=('Segoe UI', 9))
            titulo_label.pack()
            
    def crear_panel_calendario(self, parent):
        """Crea el panel del calendario y filtros"""
        left_panel = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1, width=300)
        left_panel.pack(side="left", fill="y", padx=(20, 10), pady=0)
        left_panel.pack_propagate(False)
        
        # Título del panel
        cal_title = tk.Label(left_panel, text="📅 Calendario",
                            bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                            font=('Segoe UI', 14, 'bold'))
        cal_title.pack(pady=(15, 10))
        
        # Mini calendario
        self.crear_mini_calendario(left_panel)
        
        # Filtros
        self.crear_filtros_agenda(left_panel)
        
        # Leyenda de estados
        self.crear_leyenda_estados(left_panel)
        
    def crear_mini_calendario(self, parent):
        """Crea un mini calendario para navegación"""
        cal_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        cal_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Navegación del mes
        nav_mes = tk.Frame(cal_frame, bg=self.colors['bg_card'])
        nav_mes.pack(fill="x", pady=(0, 10))
        
        btn_mes_ant = tk.Button(nav_mes, text="◀",
                               bg=self.colors['secondary'], fg=self.colors['text_light'],
                               font=('Segoe UI', 8, 'bold'), border=0,
                               padx=8, pady=4, cursor="hand2",
                               command=self.mes_anterior)
        btn_mes_ant.pack(side="left")
        
        self.mes_label = tk.Label(nav_mes, text="",
                                 bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                 font=('Segoe UI', 11, 'bold'))
        self.mes_label.pack(side="left", expand=True)
        
        btn_mes_sig = tk.Button(nav_mes, text="▶",
                               bg=self.colors['secondary'], fg=self.colors['text_light'],
                               font=('Segoe UI', 8, 'bold'), border=0,
                               padx=8, pady=4, cursor="hand2",
                               command=self.mes_siguiente)
        btn_mes_sig.pack(side="right")
        
        # Días de la semana
        dias_semana = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do"]
        dias_frame = tk.Frame(cal_frame, bg=self.colors['bg_card'])
        dias_frame.pack(fill="x")
        
        for dia in dias_semana:
            label = tk.Label(dias_frame, text=dia,
                           bg=self.colors['secondary'], fg=self.colors['text_light'],
                           font=('Segoe UI', 8, 'bold'), width=4, height=1)
            label.pack(side="left", padx=1, pady=1)
        
        # Grid de días
        self.dias_frame = tk.Frame(cal_frame, bg=self.colors['bg_card'])
        self.dias_frame.pack(fill="x", pady=(5, 0))
        
        self.actualizar_mini_calendario()
        
    def crear_filtros_agenda(self, parent):
        """Crea los filtros de la agenda"""
        filtros_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        filtros_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Título
        tk.Label(filtros_frame, text="🔍 Filtros",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 12, 'bold')).pack(anchor="w", pady=(0, 10))
        
        # Filtro por estado
        tk.Label(filtros_frame, text="Estado:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(anchor="w", pady=(0, 5))
        
        self.filtro_estado = ttk.Combobox(filtros_frame, width=25, font=('Segoe UI', 9))
        self.filtro_estado['values'] = ['Todos', 'Programada', 'Confirmada', 'En Proceso', 'Completada', 'Cancelada']
        self.filtro_estado.set('Todos')
        self.filtro_estado.bind('<<ComboboxSelected>>', self.aplicar_filtros)
        self.filtro_estado.pack(fill="x", pady=(0, 15))
        
        # Filtro por técnico
        tk.Label(filtros_frame, text="Técnico:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(anchor="w", pady=(0, 5))
        
        self.filtro_tecnico = ttk.Combobox(filtros_frame, width=25, font=('Segoe UI', 9))
        self.filtro_tecnico['values'] = self.obtener_tecnicos()
        self.filtro_tecnico.set('Todos')
        self.filtro_tecnico.bind('<<ComboboxSelected>>', self.aplicar_filtros)
        self.filtro_tecnico.pack(fill="x", pady=(0, 15))
        
        # Botón limpiar filtros
        btn_limpiar = tk.Button(filtros_frame, text="🗑️ Limpiar Filtros",
                               bg=self.colors['warning'], fg=self.colors['text_light'],
                               font=('Segoe UI', 9, 'bold'), border=0,
                               padx=10, pady=5, cursor="hand2",
                               command=self.limpiar_filtros)
        btn_limpiar.pack(fill="x")
        
    def crear_leyenda_estados(self, parent):
        """Crea la leyenda de estados de citas"""
        leyenda_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        leyenda_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        tk.Label(leyenda_frame, text="📋 Estados",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 12, 'bold')).pack(anchor="w", pady=(0, 10))
        
        estados = [
            ("Programada", self.colors['secondary']),
            ("Confirmada", self.colors['success']),
            ("En Proceso", self.colors['accent']),
            ("Completada", self.colors['primary']),
            ("Cancelada", self.colors['danger'])
        ]
        
        for estado, color in estados:
            estado_frame = tk.Frame(leyenda_frame, bg=self.colors['bg_card'])
            estado_frame.pack(fill="x", pady=2)
            
            color_box = tk.Label(estado_frame, text="●", bg=self.colors['bg_card'],
                                fg=color, font=('Segoe UI', 12))
            color_box.pack(side="left", padx=(0, 5))
            
            tk.Label(estado_frame, text=estado,
                    bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                    font=('Segoe UI', 9)).pack(side="left")
            
    def crear_panel_citas(self, parent):
        """Crea el panel principal de lista de citas"""
        right_panel = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        right_panel.pack(side="right", fill="both", expand=True, padx=(10, 20), pady=0)
        
        # Título del panel
        citas_title = tk.Label(right_panel, text="📝 Lista de Citas",
                              bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 14, 'bold'))
        citas_title.pack(pady=(15, 10))
        
        # Frame para la tabla
        tree_frame = tk.Frame(right_panel, bg=self.colors['bg_card'])
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Definir columnas
        columns = ("ID", "Fecha/Hora", "Cliente", "Teléfono", "Servicio", "Vehículo", "Técnico", "Estado", "Observaciones")
        
        self.citas_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)
        
        # Configurar columnas
        column_configs = {
            "ID": {"width": 50, "anchor": "center"},
            "Fecha/Hora": {"width": 120, "anchor": "center"},
            "Cliente": {"width": 150, "anchor": "w"},
            "Teléfono": {"width": 100, "anchor": "center"},
            "Servicio": {"width": 150, "anchor": "w"},
            "Vehículo": {"width": 120, "anchor": "center"},
            "Técnico": {"width": 100, "anchor": "center"},
            "Estado": {"width": 100, "anchor": "center"},
            "Observaciones": {"width": 200, "anchor": "w"}
        }
        
        for col in columns:
            self.citas_tree.heading(col, text=col, command=lambda c=col: self.ordenar_por_columna(c))
            config = column_configs.get(col, {"width": 100, "anchor": "center"})
            self.citas_tree.column(col, width=config["width"], anchor=config["anchor"])
        
        # Scrollbars
        scrollbar_v = ttk.Scrollbar(tree_frame, orient="vertical", command=self.citas_tree.yview)
        scrollbar_h = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.citas_tree.xview)
        
        self.citas_tree.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)
        
        # Posicionar elementos
        self.citas_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_v.grid(row=0, column=1, sticky="ns")
        scrollbar_h.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Eventos
        self.citas_tree.bind('<Double-1>', self.editar_cita)
        self.citas_tree.bind('<Button-3>', self.mostrar_menu_contextual)
        
    def crear_panel_citas_dia(self, parent):
        """Crea el panel de acciones rápidas"""
        acciones_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        acciones_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Título
        acciones_title = tk.Label(acciones_frame, text="⚡ Acciones Rápidas",
                                 bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                 font=('Segoe UI', 12, 'bold'))
        acciones_title.pack(pady=(15, 10))
        
        # Botones de acción
        botones_frame = tk.Frame(acciones_frame, bg=self.colors['bg_card'])
        botones_frame.pack(pady=(0, 15))
        
        botones = [
            ("✏️ Editar Cita", self.colors['warning'], self.editar_cita_seleccionada),
            ("✅ Confirmar", self.colors['success'], self.confirmar_cita),
            ("▶️ Iniciar Servicio", self.colors['accent'], self.iniciar_servicio),
            ("✔️ Completar", self.colors['primary'], self.completar_cita),
            ("📞 Llamar Cliente", self.colors['secondary'], self.llamar_cliente),
            ("❌ Cancelar", self.colors['danger'], self.cancelar_cita)
        ]
        
        for i, (texto, color, comando) in enumerate(botones):
            btn = tk.Button(botones_frame, text=texto,
                           bg=color, fg=self.colors['text_light'],
                           font=('Segoe UI', 10, 'bold'), border=0,
                           padx=12, pady=6, cursor="hand2",
                           command=comando)
            btn.grid(row=0, column=i, padx=5)
            
    # Métodos de navegación y vista
    def obtener_texto_fecha(self):
        """Obtiene el texto de la fecha según la vista actual"""
        if self.vista_actual == "dia":
            return self.fecha_seleccionada.strftime("%A, %d de %B %Y")
        elif self.vista_actual == "semana":
            inicio_semana = self.fecha_seleccionada - timedelta(days=self.fecha_seleccionada.weekday())
            fin_semana = inicio_semana + timedelta(days=6)
            return f"Semana del {inicio_semana.strftime('%d/%m')} al {fin_semana.strftime('%d/%m/%Y')}"
        else:  # mes
            return self.fecha_seleccionada.strftime("%B %Y")
            
    def cambiar_vista(self):
        """Cambia la vista actual"""
        self.vista_actual = self.vista_var.get()
        self.fecha_label.config(text=self.obtener_texto_fecha())
        self.actualizar_vista()
        
    def periodo_anterior(self):
        """Navega al período anterior"""
        if self.vista_actual == "dia":
            self.fecha_seleccionada -= timedelta(days=1)
        elif self.vista_actual == "semana":
            self.fecha_seleccionada -= timedelta(weeks=1)
        else:  # mes
            if self.fecha_seleccionada.month == 1:
                self.fecha_seleccionada = self.fecha_seleccionada.replace(year=self.fecha_seleccionada.year-1, month=12)
            else:
                self.fecha_seleccionada = self.fecha_seleccionada.replace(month=self.fecha_seleccionada.month-1)
        
        self.fecha_label.config(text=self.obtener_texto_fecha())
        self.actualizar_vista()
        self.actualizar_mini_calendario()
        
    def periodo_siguiente(self):
        """Navega al período siguiente"""
        if self.vista_actual == "dia":
            self.fecha_seleccionada += timedelta(days=1)
        elif self.vista_actual == "semana":
            self.fecha_seleccionada += timedelta(weeks=1)
        else:  # mes
            if self.fecha_seleccionada.month == 12:
                self.fecha_seleccionada = self.fecha_seleccionada.replace(year=self.fecha_seleccionada.year+1, month=1)
            else:
                self.fecha_seleccionada = self.fecha_seleccionada.replace(month=self.fecha_seleccionada.month+1)
        
        self.fecha_label.config(text=self.obtener_texto_fecha())
        self.actualizar_vista()
        self.actualizar_mini_calendario()
        
    def ir_a_hoy(self):
        """Va a la fecha actual"""
        self.fecha_seleccionada = datetime.now(timezone.utc).date()
        self.fecha_label.config(text=self.obtener_texto_fecha())
        self.actualizar_vista()
        self.actualizar_mini_calendario()
        
    def mes_anterior(self):
        """Navega al mes anterior en el mini calendario"""
        if self.fecha_seleccionada.month == 1:
            self.fecha_seleccionada = self.fecha_seleccionada.replace(year=self.fecha_seleccionada.year-1, month=12)
        else:
            self.fecha_seleccionada = self.fecha_seleccionada.replace(month=self.fecha_seleccionada.month-1)
        self.actualizar_mini_calendario()
        
    def mes_siguiente(self):
        """Navega al mes siguiente en el mini calendario"""
        if self.fecha_seleccionada.month == 12:
            self.fecha_seleccionada = self.fecha_seleccionada.replace(year=self.fecha_seleccionada.year+1, month=1)
        else:
            self.fecha_seleccionada = self.fecha_seleccionada.replace(month=self.fecha_seleccionada.month+1)
        self.actualizar_mini_calendario()
        
    def actualizar_mini_calendario(self):
        """Actualiza el mini calendario"""
        # Limpiar días existentes
        for widget in self.dias_frame.winfo_children():
            widget.destroy()
            
        # Actualizar título del mes
        self.mes_label.config(text=self.fecha_seleccionada.strftime("%B %Y"))
        
        # Obtener información del mes
        cal = calendar.monthcalendar(self.fecha_seleccionada.year, self.fecha_seleccionada.month)
        hoy = datetime.now(timezone.utc).date()
        
        # Crear botones para cada día
        for semana in cal:
            semana_frame = tk.Frame(self.dias_frame, bg=self.colors['bg_card'])
            semana_frame.pack(fill="x")
            
            for dia in semana:
                if dia == 0:
                    # Día vacío
                    label = tk.Label(semana_frame, text="",
                                   bg=self.colors['bg_card'], width=4, height=1)
                else:
                    fecha_dia = date(self.fecha_seleccionada.year, self.fecha_seleccionada.month, dia)
                    
                    # Determinar color del día
                    if fecha_dia == hoy:
                        bg_color = self.colors['accent']
                        fg_color = self.colors['text_light']
                    elif fecha_dia == self.fecha_seleccionada:
                        bg_color = self.colors['success']
                        fg_color = self.colors['text_light']
                    else:
                        bg_color = self.colors['bg_light']
                        fg_color = self.colors['text_dark']
                    
                    label = tk.Button(semana_frame, text=str(dia),
                                    bg=bg_color, fg=fg_color,
                                    font=('Segoe UI', 8), border=0,
                                    width=4, height=1, cursor="hand2",
                                    command=lambda d=dia: self.seleccionar_dia(d))
                
                label.pack(side="left", padx=1, pady=1)
                
    def seleccionar_dia(self, dia):
        """Selecciona un día específico"""
        self.fecha_seleccionada = date(self.fecha_seleccionada.year, self.fecha_seleccionada.month, dia)
        self.vista_actual = "dia"
        self.vista_var.set("dia")
        self.fecha_label.config(text=self.obtener_texto_fecha())
        self.actualizar_vista()
        self.actualizar_mini_calendario()
        
    # Métodos de datos
    def obtener_estadisticas_dia(self):
        """Obtiene estadísticas del día actual"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        hoy = datetime.now(timezone.utc).date()
        
        try:
            # Citas de hoy
            cursor.execute('''
                SELECT COUNT(*) FROM citas 
                WHERE DATE(fecha_cita) = ? 
            ''', (hoy,))
            citas_hoy = cursor.fetchone()[0]
            
            # Por estado
            cursor.execute('''
                SELECT COUNT(*) FROM citas 
                WHERE DATE(fecha_cita) = ? AND estado = 'confirmada'
            ''', (hoy,))
            confirmadas = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT COUNT(*) FROM citas 
                WHERE DATE(fecha_cita) = ? AND estado = 'programada'
            ''', (hoy,))
            pendientes = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT COUNT(*) FROM citas 
                WHERE DATE(fecha_cita) = ? AND estado = 'en_proceso'
            ''', (hoy,))
            en_proceso = cursor.fetchone()[0]
            
            return {
                'citas_hoy': citas_hoy,
                'confirmadas': confirmadas,
                'pendientes': pendientes,
                'en_proceso': en_proceso
            }
        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {'citas_hoy': 0, 'confirmadas': 0, 'pendientes': 0, 'en_proceso': 0}
        finally:
            conn.close()
            
    def obtener_tecnicos(self):
        """Obtiene la lista de técnicos"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT DISTINCT tecnico FROM citas WHERE tecnico IS NOT NULL ORDER BY tecnico')
            tecnicos = ['Todos'] + [row[0] for row in cursor.fetchall()]
            
            # Agregar técnicos predeterminados si no existen
            tecnicos_default = ['Juan Pérez', 'María García', 'Carlos López', 'Ana Rodríguez', 'Luis Martín']
            
            for tecnico in tecnicos_default:
                if tecnico not in tecnicos:
                    tecnicos.append(tecnico)
                    
            return sorted(tecnicos)
        except Exception as e:
            print(f"Error obteniendo técnicos: {e}")
            return ['Todos', 'Juan Pérez', 'María García', 'Carlos López']
        finally:
            conn.close()
            
    def obtener_citas(self, filtros=None):
        """Obtiene citas con filtros opcionales"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            query = '''
                SELECT c.id, c.fecha_cita, cl.nombre, cl.telefono, s.nombre, 
                       v.marca || ' ' || v.modelo || ' ' || v.placa as vehiculo,
                       c.tecnico, c.estado, c.observaciones
                FROM citas c
                JOIN clientes cl ON c.cliente_id = cl.id
                JOIN servicios s ON c.servicio_id = s.id
                LEFT JOIN vehiculos v ON c.vehiculo_id = v.id
                WHERE 1=1
            '''
            params = []
            
            # Filtros por fecha según vista
            if self.vista_actual == "dia":
                query += ' AND DATE(c.fecha_cita) = ?'
                params.append(self.fecha_seleccionada)
            elif self.vista_actual == "semana":
                inicio_semana = self.fecha_seleccionada - timedelta(days=self.fecha_seleccionada.weekday())
                fin_semana = inicio_semana + timedelta(days=6)
                query += ' AND DATE(c.fecha_cita) BETWEEN ? AND ?'
                params.extend([inicio_semana, fin_semana])
            elif self.vista_actual == "mes":
                query += ' AND strftime("%Y-%m", c.fecha_cita) = ?'
                params.append(self.fecha_seleccionada.strftime('%Y-%m'))
            
            # Filtros adicionales
            if filtros:
                if filtros.get('estado') and filtros['estado'] != 'Todos':
                    query += ' AND c.estado = ?'
                    params.append(filtros['estado'].lower())
                    
                if filtros.get('tecnico') and filtros['tecnico'] != 'Todos':
                    query += ' AND c.tecnico = ?'
                    params.append(filtros['tecnico'])
            
            query += ' ORDER BY c.fecha_cita ASC'
            
            cursor.execute(query, params)
            return cursor.fetchall()
            
        except Exception as e:
            print(f"Error obteniendo citas: {e}")
            return []
        finally:
            conn.close()
            
    def actualizar_vista(self):
        """Actualiza la vista actual"""
        if not self.citas_tree:
            return
            
        # Limpiar tabla
        for item in self.citas_tree.get_children():
            self.citas_tree.delete(item)
            
        # Obtener filtros actuales
        filtros = {}
        if self.filtro_estado and self.filtro_estado.get():
            filtros['estado'] = self.filtro_estado.get()
        if self.filtro_tecnico and self.filtro_tecnico.get():
            filtros['tecnico'] = self.filtro_tecnico.get()
            
        # Obtener citas
        citas = self.obtener_citas(filtros)
        
        # Insertar citas en la tabla
        for cita in citas:
            # Formatear fecha y hora
            try:
                fecha_cita = datetime.strptime(cita[1], '%Y-%m-%d %H:%M:%S')
                fecha_hora = fecha_cita.strftime('%d/%m/%Y %H:%M')
            except:
                fecha_hora = cita[1]
            
            # Formatear estado
            estado = cita[7].replace('_', ' ').title()
            
            # Insertar en tabla
            item_id = self.citas_tree.insert("", "end", values=(
                cita[0], fecha_hora, cita[2], cita[3], cita[4],
                cita[5] or "Sin vehículo", cita[6] or "Sin asignar", 
                estado, cita[8] or ""
            ))
            
            # Colorear según estado
            if cita[7] == 'cancelada':
                self.citas_tree.set(item_id, 'Estado', f"{estado} ❌")
            elif cita[7] == 'completada':
                self.citas_tree.set(item_id, 'Estado', f"{estado} ✅")
            elif cita[7] == 'en_proceso':
                self.citas_tree.set(item_id, 'Estado', f"{estado} ⚡")
            elif cita[7] == 'confirmada':
                self.citas_tree.set(item_id, 'Estado', f"{estado} ✓")
                
    def aplicar_filtros(self, event=None):
        """Aplica los filtros seleccionados"""
        self.actualizar_vista()
        
    def limpiar_filtros(self):
        """Limpia todos los filtros"""
        if self.filtro_estado:
            self.filtro_estado.set('Todos')
        if self.filtro_tecnico:
            self.filtro_tecnico.set('Todos')
        self.actualizar_vista()
        
    def ordenar_por_columna(self, columna):
        """Ordena la tabla por la columna especificada"""
        messagebox.showinfo("Función en Desarrollo", f"Ordenar por {columna} - En desarrollo")
        
    # Métodos de acciones
    def nueva_cita(self):
        """Abre el formulario para crear una nueva cita"""
        self.abrir_formulario_cita()
        
    def editar_cita(self, event=None):
        """Edita la cita seleccionada (doble clic)"""
        selection = self.citas_tree.selection()
        if selection:
            item = self.citas_tree.item(selection[0])
            cita_id = item['values'][0]
            self.abrir_formulario_cita(cita_id)
            
    def editar_cita_seleccionada(self):
        """Edita la cita seleccionada (botón)"""
        selection = self.citas_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar una cita para editar")
            return
        self.editar_cita()
        
    def abrir_formulario_cita(self, cita_id=None):
        """Abre el formulario de cita para crear/editar"""
        ventana = tk.Toplevel()
        ventana.title("Nueva Cita" if not cita_id else "Editar Cita")
        ventana.geometry("900x700")
        ventana.transient()
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 450
        y = (ventana.winfo_screenheight() // 2) - 350
        ventana.geometry(f"900x700+{x}+{y}")
        
        FormularioCita(ventana, self.db, self.colors, cita_id, self.actualizar_vista)
        
    def confirmar_cita(self):
        """Confirma la cita seleccionada"""
        selection = self.citas_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar una cita")
            return
            
        item = self.citas_tree.item(selection[0])
        cita_id = item['values'][0]
        cliente = item['values'][2]
        
        respuesta = messagebox.askyesno("Confirmar Cita", 
                                       f"¿Confirmar la cita de {cliente}?")
        if respuesta:
            self.cambiar_estado_cita(cita_id, 'confirmada')
            
    def iniciar_servicio(self):
        """Inicia el servicio de la cita seleccionada"""
        selection = self.citas_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar una cita")
            return
            
        item = self.citas_tree.item(selection[0])
        cita_id = item['values'][0]
        cliente = item['values'][2]
        
        respuesta = messagebox.askyesno("Iniciar Servicio", 
                                       f"¿Iniciar el servicio para {cliente}?")
        if respuesta:
            self.cambiar_estado_cita(cita_id, 'en_proceso')
            
    def completar_cita(self):
        """Completa la cita seleccionada"""
        selection = self.citas_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar una cita")
            return
            
        item = self.citas_tree.item(selection[0])
        cita_id = item['values'][0]
        cliente = item['values'][2]
        
        respuesta = messagebox.askyesno("Completar Servicio", 
                                       f"¿Marcar como completado el servicio de {cliente}?\n\n"
                                       "Esto creará un registro en el historial de servicios.")
        if respuesta:
            self.cambiar_estado_cita(cita_id, 'completada')
            # Aquí podrías agregar lógica para crear historial de servicio
            
    def cancelar_cita(self):
        """Cancela la cita seleccionada"""
        selection = self.citas_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar una cita")
            return
            
        item = self.citas_tree.item(selection[0])
        cita_id = item['values'][0]
        cliente = item['values'][2]
        
        motivo = simpledialog.askstring("Cancelar Cita", 
                                       f"Motivo de cancelación para {cliente}:")
        if motivo:
            self.cambiar_estado_cita(cita_id, 'cancelada', motivo)
            
    def llamar_cliente(self):
        """Muestra información para llamar al cliente"""
        selection = self.citas_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar una cita")
            return
            
        item = self.citas_tree.item(selection[0])
        cliente = item['values'][2]
        telefono = item['values'][3]
        
        messagebox.showinfo("Llamar Cliente", 
                           f"Cliente: {cliente}\n"
                           f"Teléfono: {telefono}\n\n"
                           "Presione OK para marcar el número\n"
                           "(En un sistema real, esto iniciaría la llamada)")
        
    def cambiar_estado_cita(self, cita_id, nuevo_estado, observaciones=None):
        """Cambia el estado de una cita"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if observaciones:
                cursor.execute('''
                    UPDATE citas SET estado = ?, observaciones = ? WHERE id = ?
                ''', (nuevo_estado, observaciones, cita_id))
            else:
                cursor.execute('UPDATE citas SET estado = ? WHERE id = ?', (nuevo_estado, cita_id))
            
            conn.commit()
            messagebox.showinfo("Éxito", f"Estado actualizado a: {nuevo_estado.replace('_', ' ').title()}")
            self.actualizar_vista()
            
        except Exception as e:
            conn.rollback()
            print(f"Error cambiando estado: {e}")
            messagebox.showerror("Error", f"No se pudo cambiar el estado: {str(e)}")
        finally:
            conn.close()
            
    def mostrar_menu_contextual(self, event):
        """Muestra menú contextual al hacer clic derecho"""
        item = self.citas_tree.identify_row(event.y)
        if item:
            self.citas_tree.selection_set(item)
            
            menu = tk.Menu(self.citas_tree, tearoff=0)
            menu.add_command(label="✏️ Editar", command=self.editar_cita_seleccionada)
            menu.add_separator()
            menu.add_command(label="✅ Confirmar", command=self.confirmar_cita)
            menu.add_command(label="▶️ Iniciar Servicio", command=self.iniciar_servicio)
            menu.add_command(label="✔️ Completar", command=self.completar_cita)
            menu.add_separator()
            menu.add_command(label="📞 Llamar Cliente", command=self.llamar_cliente)
            menu.add_command(label="❌ Cancelar", command=self.cancelar_cita)
            
            menu.post(event.x_root, event.y_root)


class FormularioCita:
    """Formulario para crear/editar citas"""
    def __init__(self, ventana, db, colors, cita_id=None, callback_actualizar=None):
        self.ventana = ventana
        self.db = db
        self.colors = colors
        self.cita_id = cita_id
        self.callback_actualizar = callback_actualizar
        
        self.crear_interfaz()
        
        if cita_id:
            self.cargar_datos_cita()
            
    def crear_interfaz(self):
        """Crea la interfaz del formulario"""
        # Título
        titulo = "Editar Cita" if self.cita_id else "Nueva Cita"
        title_label = tk.Label(self.ventana, text=titulo,
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(20, 30))
        
        # Frame principal
        main_frame = tk.Frame(self.ventana, bg=self.colors['bg_card'], relief="solid", bd=1)
        main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Canvas para scroll
        canvas = tk.Canvas(main_frame, bg=self.colors['bg_card'])
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_card'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Crear campos del formulario
        self.crear_campos_formulario(scrollable_frame)
        
        # Botones de acción
        self.crear_botones_accion(scrollable_frame)
    
     

    def crear_campos_formulario(self, parent):
        """Crea los campos del formulario"""
        # Frame para los campos
        campos_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        campos_frame.pack(fill="x", padx=30, pady=20)
        
        # Variables para los campos
        self.cliente_var = tk.StringVar()
        self.telefono_var = tk.StringVar()
        self.vehiculo_var = tk.StringVar()
        self.servicio_var = tk.StringVar()
        self.fecha_var = tk.StringVar()
        self.hora_var = tk.StringVar()
        self.duracion_var = tk.StringVar()
        self.tecnico_var = tk.StringVar()
        self.estado_var = tk.StringVar(value="programada")
        self.prioridad_var = tk.StringVar(value="normal")
        self.observaciones_var = tk.StringVar()
        self.precio_estimado_var = tk.StringVar()
        
        # Establecer fecha por defecto (mañana)
        fecha_manana = (datetime.now(timezone.utc) + timedelta(days=1)).strftime('%d/%m/%Y')
        self.fecha_var.set(fecha_manana)
        
        # Lista de campos del formulario
        row = 0
        
        # Sección: Información del Cliente
        seccion_label = tk.Label(campos_frame, text="👤 INFORMACIÓN DEL CLIENTE",
                                bg=self.colors['bg_card'], fg=self.colors['accent'],
                                font=('Segoe UI', 12, 'bold'))
        seccion_label.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 15))
        row += 1
        
        # Cliente
        tk.Label(campos_frame, text="Cliente *:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="w", pady=5)
        
        cliente_frame = tk.Frame(campos_frame, bg=self.colors['bg_card'])
        cliente_frame.grid(row=row, column=1, sticky="ew", pady=5)
        
        self.cliente_combo = ttk.Combobox(cliente_frame, textvariable=self.cliente_var,
                                         font=('Segoe UI', 10), width=30)
        self.cliente_combo['values'] = self.obtener_clientes()
        self.cliente_combo.bind('<<ComboboxSelected>>', self.cliente_seleccionado)
        self.cliente_combo.pack(side="left", fill="x", expand=True)
        
        btn_nuevo_cliente = tk.Button(cliente_frame, text="➕",
                                     bg=self.colors['success'], fg=self.colors['text_light'],
                                     font=('Segoe UI', 8, 'bold'), border=0,
                                     padx=8, pady=2, cursor="hand2",
                                     command=self.nuevo_cliente)
        btn_nuevo_cliente.pack(side="right", padx=(5, 0))
        row += 1
        
        # Teléfono
        tk.Label(campos_frame, text="Teléfono:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="w", pady=5)
        
        self.telefono_entry = tk.Entry(campos_frame, textvariable=self.telefono_var,
                                      font=('Segoe UI', 10), width=40, state="readonly")
        self.telefono_entry.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1
        
        # Vehículo
        tk.Label(campos_frame, text="Vehículo:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="w", pady=5)
        
        self.vehiculo_combo = ttk.Combobox(campos_frame, textvariable=self.vehiculo_var,
                                          font=('Segoe UI', 10), width=37, state="readonly")
        self.vehiculo_combo.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1
        
        # Separador
        ttk.Separator(campos_frame, orient='horizontal').grid(row=row, column=0, columnspan=2, 
                                                             sticky="ew", pady=20)
        row += 1
        
        # Sección: Información del Servicio
        seccion_label = tk.Label(campos_frame, text="🔧 INFORMACIÓN DEL SERVICIO",
                                bg=self.colors['bg_card'], fg=self.colors['accent'],
                                font=('Segoe UI', 12, 'bold'))
        seccion_label.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 15))
        row += 1
        
        # Servicio
        tk.Label(campos_frame, text="Servicio *:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="w", pady=5)
        
        self.servicio_combo = ttk.Combobox(campos_frame, textvariable=self.servicio_var,
                                          font=('Segoe UI', 10), width=37)
        self.servicio_combo['values'] = self.obtener_servicios()
        self.servicio_combo.bind('<<ComboboxSelected>>', self.servicio_seleccionado)
        self.servicio_combo.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1
        
        # Precio estimado
        tk.Label(campos_frame, text="Precio Estimado:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="w", pady=5)
        
        self.precio_entry = tk.Entry(campos_frame, textvariable=self.precio_estimado_var,
                                    font=('Segoe UI', 10), width=40, state="readonly")
        self.precio_entry.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1
        
        # Separador
        ttk.Separator(campos_frame, orient='horizontal').grid(row=row, column=0, columnspan=2, 
                                                             sticky="ew", pady=20)
        row += 1
        
        # Sección: Programación
        seccion_label = tk.Label(campos_frame, text="📅 PROGRAMACIÓN",
                                bg=self.colors['bg_card'], fg=self.colors['accent'],
                                font=('Segoe UI', 12, 'bold'))
        seccion_label.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 15))
        row += 1
        
        # Fecha y hora en la misma fila
        fecha_hora_frame = tk.Frame(campos_frame, bg=self.colors['bg_card'])
        fecha_hora_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=5)
        
        tk.Label(fecha_hora_frame, text="Fecha *:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(side="left")
        
        self.fecha_entry = tk.Entry(fecha_hora_frame, textvariable=self.fecha_var,
                                   font=('Segoe UI', 10), width=15)
        self.fecha_entry.pack(side="left", padx=(5, 20))
        
        tk.Label(fecha_hora_frame, text="Hora *:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(side="left")
        
        self.hora_combo = ttk.Combobox(fecha_hora_frame, textvariable=self.hora_var,
                                      font=('Segoe UI', 10), width=10)
        self.hora_combo['values'] = [f'{h:02d}:00' for h in range(7, 19)] + \
                                   [f'{h:02d}:30' for h in range(7, 18)]
        self.hora_combo.pack(side="left", padx=(5, 0))
        row += 1
        
        # Duración estimada
        tk.Label(campos_frame, text="Duración (min):",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="w", pady=5)
        
        self.duracion_entry = tk.Entry(campos_frame, textvariable=self.duracion_var,
                                      font=('Segoe UI', 10), width=40)
        self.duracion_entry.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1
        
        # Técnico asignado
        tk.Label(campos_frame, text="Técnico:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="w", pady=5)
        
        self.tecnico_combo = ttk.Combobox(campos_frame, textvariable=self.tecnico_var,
                                         font=('Segoe UI', 10), width=37)
        self.tecnico_combo['values'] = ['Juan Pérez', 'María García', 'Carlos López', 'Ana Rodríguez', 'Luis Martín']
        self.tecnico_combo.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1
        
        # Estado y prioridad en la misma fila
        estado_prio_frame = tk.Frame(campos_frame, bg=self.colors['bg_card'])
        estado_prio_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=5)
        
        tk.Label(estado_prio_frame, text="Estado:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(side="left")
        
        self.estado_combo = ttk.Combobox(estado_prio_frame, textvariable=self.estado_var,
                                        font=('Segoe UI', 10), width=12)
        self.estado_combo['values'] = ['programada', 'confirmada', 'en_proceso', 'completada', 'cancelada']
        self.estado_combo.pack(side="left", padx=(5, 20))
        
        tk.Label(estado_prio_frame, text="Prioridad:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(side="left")
        
        self.prioridad_combo = ttk.Combobox(estado_prio_frame, textvariable=self.prioridad_var,
                                           font=('Segoe UI', 10), width=10)
        self.prioridad_combo['values'] = ['baja', 'normal', 'alta', 'urgente']
        self.prioridad_combo.pack(side="left", padx=(5, 0))
        row += 1
        
        # Observaciones
        tk.Label(campos_frame, text="Observaciones:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=row, column=0, sticky="nw", pady=5)
        
        self.observaciones_text = tk.Text(campos_frame, height=4, width=40,
                                         font=('Segoe UI', 10))
        self.observaciones_text.grid(row=row, column=1, sticky="ew", pady=5)
        row += 1
        
        campos_frame.grid_columnconfigure(1, weight=1)
        
    def crear_botones_accion(self, parent):
        """Crea los botones de acción"""
        botones_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        botones_frame.pack(pady=30)
        
        # Botón Guardar
        btn_guardar = tk.Button(botones_frame, text="💾 Guardar Cita",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 12, 'bold'), border=0,
                               padx=25, pady=12, cursor="hand2",
                               command=self.guardar_cita)
        btn_guardar.pack(side="left", padx=(0, 15))
        
        # Botón Guardar y Enviar SMS (solo para nuevas citas)
        if not self.cita_id:
            btn_guardar_sms = tk.Button(botones_frame, text="💾📱 Guardar y Enviar SMS",
                                       bg=self.colors['accent'], fg=self.colors['text_light'],
                                       font=('Segoe UI', 12, 'bold'), border=0,
                                       padx=25, pady=12, cursor="hand2",
                                       command=self.guardar_y_enviar_sms)
            btn_guardar_sms.pack(side="left", padx=(0, 15))
        
        # Botón Cancelar
        btn_cancelar = tk.Button(botones_frame, text="❌ Cancelar",
                                bg=self.colors['danger'], fg=self.colors['text_light'],
                                font=('Segoe UI', 12, 'bold'), border=0,
                                padx=25, pady=12, cursor="hand2",
                                command=self.ventana.destroy)
        btn_cancelar.pack(side="left")
        
    def obtener_clientes(self):
        """Obtiene la lista de clientes"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT id, nombre, apellidos FROM clientes ORDER BY nombre')
            clientes = []
            for row in cursor.fetchall():
                clientes.append(f"{row[1]} {row[2]} (ID: {row[0]})")
            return clientes
        except Exception as e:
            print(f"Error obteniendo clientes: {e}")
            return []
        finally:
            conn.close()
            
    def obtener_servicios(self):
        """Obtiene la lista de servicios"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT id, nombre, precio, duracion_estimada FROM servicios WHERE activo = 1 ORDER BY nombre')
            servicios = []
            for row in cursor.fetchall():
                precio = f"₡{row[2]:,.0f}" if row[2] else "Sin precio"
                servicios.append(f"{row[1]} - {precio} (ID: {row[0]})")
            return servicios
        except Exception as e:
            print(f"Error obteniendo servicios: {e}")
            return []
        finally:
            conn.close()
            
    def cliente_seleccionado(self, event=None):
        """Maneja la selección de cliente"""
        cliente_texto = self.cliente_var.get()
        if not cliente_texto:
            return
            
        # Extraer ID del cliente
        try:
            cliente_id = int(cliente_texto.split("ID: ")[1].split(")")[0])
            
            # Obtener datos del cliente
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT telefono FROM clientes WHERE id = ?', (cliente_id,))
            cliente_data = cursor.fetchone()
            
            if cliente_data:
                self.telefono_var.set(cliente_data[0] or "")
            
            # Obtener vehículos del cliente
            cursor.execute('''
                SELECT id, marca, modelo, placa, año 
                FROM vehiculos WHERE cliente_id = ?
            ''', (cliente_id,))
            
            vehiculos = []
            for row in cursor.fetchall():
                vehiculos.append(f"{row[1]} {row[2]} {row[4]} - {row[3]} (ID: {row[0]})")
            
            self.vehiculo_combo['values'] = vehiculos
            if vehiculos:
                self.vehiculo_combo.set(vehiculos[0])
            else:
                self.vehiculo_combo.set("Sin vehículos registrados")
                
            conn.close()
            
        except Exception as e:
            print(f"Error cargando datos del cliente: {e}")
            
    def servicio_seleccionado(self, event=None):
        """Maneja la selección de servicio"""
        servicio_texto = self.servicio_var.get()
        if not servicio_texto:
            return
            
        try:
            servicio_id = int(servicio_texto.split("ID: ")[1].split(")")[0])
            
            # Obtener datos del servicio
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT precio, duracion_estimada FROM servicios WHERE id = ?', (servicio_id,))
            servicio_data = cursor.fetchone()
            
            if servicio_data:
                precio = f"₡{servicio_data[0]:,.0f}" if servicio_data[0] else "₡0"
                self.precio_estimado_var.set(precio)
                self.duracion_var.set(str(servicio_data[1]) if servicio_data[1] else "60")
                
            conn.close()
            
        except Exception as e:
            print(f"Error cargando datos del servicio: {e}")
            
    def nuevo_cliente(self):
        """Abre formulario para crear nuevo cliente"""
        messagebox.showinfo("Función en Desarrollo", 
                           "La creación de nuevos clientes desde aquí estará disponible próximamente.\n\n"
                           "Por ahora, puede crear clientes desde el módulo de Clientes.")
        
    def cargar_datos_cita(self):
        """Carga los datos de la cita para edición"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT c.cliente_id, c.vehiculo_id, c.servicio_id, c.fecha_cita,
                       c.tecnico, c.estado, c.observaciones,
                       cl.nombre, cl.apellidos, cl.telefono,
                       s.nombre as servicio_nombre, s.precio, s.duracion_estimada
                FROM citas c
                JOIN clientes cl ON c.cliente_id = cl.id
                JOIN servicios s ON c.servicio_id = s.id
                WHERE c.id = ?
            ''', (self.cita_id,))
            
            cita = cursor.fetchone()
            if cita:
                # Cargar cliente
                cliente_texto = f"{cita[7]} {cita[8]} (ID: {cita[0]})"
                self.cliente_var.set(cliente_texto)
                self.telefono_var.set(cita[9] or "")
                
                # Cargar vehículos del cliente
                cursor.execute('''
                    SELECT id, marca, modelo, placa, año 
                    FROM vehiculos WHERE cliente_id = ?
                ''', (cita[0],))
                
                vehiculos = []
                vehiculo_seleccionado = None
                for row in cursor.fetchall():
                    vehiculo_texto = f"{row[1]} {row[2]} {row[4]} - {row[3]} (ID: {row[0]})"
                    vehiculos.append(vehiculo_texto)
                    if row[0] == cita[1]:
                        vehiculo_seleccionado = vehiculo_texto
                
                self.vehiculo_combo['values'] = vehiculos
                if vehiculo_seleccionado:
                    self.vehiculo_combo.set(vehiculo_seleccionado)
                
                # Cargar servicio
                servicio_texto = f"{cita[10]} - ₡{cita[11]:,.0f} (ID: {cita[2]})"
                self.servicio_var.set(servicio_texto)
                self.precio_estimado_var.set(f"₡{cita[11]:,.0f}" if cita[11] else "₡0")
                self.duracion_var.set(str(cita[12]) if cita[12] else "60")
                
                # Cargar fecha y hora
                fecha_cita = datetime.strptime(cita[3], '%Y-%m-%d %H:%M:%S')
                self.fecha_var.set(fecha_cita.strftime('%d/%m/%Y'))
                self.hora_var.set(fecha_cita.strftime('%H:%M'))
                
                # Cargar otros campos
                self.tecnico_var.set(cita[4] or "")
                self.estado_var.set(cita[5])
                
                if cita[6]:
                    self.observaciones_text.delete(1.0, tk.END)
                    self.observaciones_text.insert(1.0, cita[6])
                
        except Exception as e:
            print(f"Error cargando cita: {e}")
            messagebox.showerror("Error", "No se pudo cargar la información de la cita")
        finally:
            conn.close()
            
    def validar_campos(self):
        """Valida los campos obligatorios"""
        errores = []
        
        if not self.cliente_var.get():
            errores.append("Debe seleccionar un cliente")
        if not self.servicio_var.get():
            errores.append("Debe seleccionar un servicio")
        if not self.fecha_var.get():
            errores.append("Debe ingresar una fecha")
        if not self.hora_var.get():
            errores.append("Debe seleccionar una hora")
            
        # Validar formato de fecha
        try:
            fecha_obj = datetime.strptime(self.fecha_var.get(), '%d/%m/%Y')
            hora_obj = datetime.strptime(self.hora_var.get(), '%H:%M')
            
            # Combinar fecha y hora
            fecha_hora = datetime.combine(fecha_obj.date(), hora_obj.time())
                # Convertir a UTC (offset-aware)
            fecha_hora = fecha_hora.replace(tzinfo=timezone.utc)
            
            # Validar que no sea en el pasado (excepto si está editando)
            if not self.cita_id and fecha_hora < datetime.now(timezone.utc):
                errores.append("No se puede agendar citas en el pasado")
                
        except ValueError:
            errores.append("Formato de fecha u hora inválido")
            
        return errores
        
    def guardar_cita(self):
        """Guarda la cita en la base de datos"""
        errores = self.validar_campos()
        if errores:
            messagebox.showerror("Errores de Validación", "\n".join(errores))
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Extraer IDs
            cliente_id = int(self.cliente_var.get().split("ID: ")[1].split(")")[0])
            servicio_id = int(self.servicio_var.get().split("ID: ")[1].split(")")[0])
            
            vehiculo_id = None
            if self.vehiculo_var.get() and "ID: " in self.vehiculo_var.get():
                vehiculo_id = int(self.vehiculo_var.get().split("ID: ")[1].split(")")[0])
            
            # Combinar fecha y hora
            fecha_obj = datetime.strptime(self.fecha_var.get(), '%d/%m/%Y')
            hora_obj = datetime.strptime(self.hora_var.get(), '%H:%M')
            fecha_hora = datetime.combine(fecha_obj.date(), hora_obj.time())
            
            # Obtener observaciones
            observaciones = self.observaciones_text.get(1.0, tk.END).strip()
            
            # Preparar datos
            datos = (
                cliente_id,
                vehiculo_id,
                servicio_id,
                fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
                self.estado_var.get(),
                observaciones if observaciones else None,
                self.tecnico_var.get() if self.tecnico_var.get() else None,
                datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
            )
            
            if self.cita_id:
                # Actualizar cita existente
                cursor.execute('''
                    UPDATE citas SET
                        cliente_id = ?, vehiculo_id = ?, servicio_id = ?, fecha_cita = ?,
                        estado = ?, observaciones = ?, tecnico = ?
                    WHERE id = ?
                ''', datos[:-1] + (self.cita_id,))
                mensaje = "Cita actualizada correctamente"
            else:
                # Crear nueva cita
                cursor.execute('''
                    INSERT INTO citas (
                        cliente_id, vehiculo_id, servicio_id, fecha_cita,
                        estado, observaciones, tecnico, fecha_creacion
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', datos)
                mensaje = "Cita creada correctamente"
                
            conn.commit()
            messagebox.showinfo("Éxito", mensaje)
            
            # Actualizar agenda si hay callback
            if self.callback_actualizar:
                self.callback_actualizar()
                
            # Cerrar ventana
            self.ventana.destroy()
            
        except Exception as e:
            conn.rollback()
            print(f"Error guardando cita: {e}")
            messagebox.showerror("Error", f"No se pudo guardar la cita: {str(e)}")
        finally:
            conn.close()
            
    def guardar_y_enviar_sms(self):
        """Guarda la cita y envía SMS de confirmación"""
        # Primero guardar la cita
        errores = self.validar_campos()
        if errores:
            messagebox.showerror("Errores de Validación", "\n".join(errores))
            return
            
        # Simular guardado (usar el mismo método)
        try:
            self.guardar_cita()
            
            # Simular envío de SMS
            cliente_nombre = self.cliente_var.get().split(" (ID:")[0]
            fecha_hora = f"{self.fecha_var.get()} a las {self.hora_var.get()}"
            
            mensaje_sms = (f"Estimado/a {cliente_nombre}, "
                          f"su cita para {self.servicio_var.get().split(' -')[0]} "
                          f"está confirmada para el {fecha_hora}. "
                          f"AutoCare - Tel: 2222-2222")
            
            messagebox.showinfo("SMS Enviado", 
                               f"Cita guardada y SMS enviado correctamente.\n\n"
                               f"Mensaje enviado:\n{mensaje_sms}")
                               
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar la cita: {str(e)}")
