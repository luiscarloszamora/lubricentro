# modules/clientes.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import re

class ClientesManager:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        self.clientes_tree = None
        self.buscar_var = None
        self.filtro_estado = None
        
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz completa de gestión de clientes"""
        # Título principal
        title_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        title_frame.pack(fill="x", pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="GESTIÓN DE CLIENTES",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(side="left")
        
        # Botones de acción principales
        actions_frame = tk.Frame(title_frame, bg=self.colors['bg_light'])
        actions_frame.pack(side="right")
        
        btn_nuevo = tk.Button(actions_frame, text="Nuevo Cliente",
                             bg=self.colors['success'], fg=self.colors['text_light'],
                             font=('Segoe UI', 11, 'bold'), border=0,
                             padx=15, pady=8, cursor="hand2",
                             command=self.nuevo_cliente)
        btn_nuevo.pack(side="left", padx=(0, 10))
        
        # Panel de filtros y búsqueda
        self.crear_panel_filtros(parent)
        
        # Estadísticas rápidas
        self.mostrar_estadisticas(parent)
        
        # Tabla principal de clientes
        self.crear_tabla_clientes(parent)
        
        # Panel de acciones para clientes seleccionados
        self.crear_panel_acciones(parent)
        
        # Cargar datos iniciales
        self.actualizar_tabla()
        
    def crear_panel_filtros(self, parent):
        """Crea el panel de filtros y búsqueda"""
        filtros_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        filtros_frame.pack(fill="x", pady=(0, 20), padx=20)
        
        filter_title = tk.Label(filtros_frame, text="Filtros y Búsqueda",
                               bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                               font=('Segoe UI', 12, 'bold'))
        filter_title.pack(pady=(15, 10))
        
        controls_frame = tk.Frame(filtros_frame, bg=self.colors['bg_card'])
        controls_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Búsqueda
        tk.Label(controls_frame, text="Buscar:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, sticky="w", padx=(0, 5))
        
        self.buscar_var = tk.StringVar()
        self.buscar_var.trace('w', self.filtrar_clientes)
        buscar_entry = tk.Entry(controls_frame, textvariable=self.buscar_var,
                               font=('Segoe UI', 10), width=30)
        buscar_entry.grid(row=0, column=1, padx=(0, 20), sticky="w")
        
        # Filtro por estado
        tk.Label(controls_frame, text="Estado:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, sticky="w", padx=(0, 5))
        
        self.filtro_estado = ttk.Combobox(controls_frame, width=12, font=('Segoe UI', 10))
        self.filtro_estado['values'] = ['Todos', 'Activos', 'VIP', 'Nuevos', 'Inactivos']
        self.filtro_estado.set('Todos')
        self.filtro_estado.bind('<<ComboboxSelected>>', self.filtrar_clientes)
        self.filtro_estado.grid(row=0, column=3, padx=(0, 20), sticky="w")
        
        # Botón limpiar filtros
        btn_limpiar = tk.Button(controls_frame, text="Limpiar",
                               bg=self.colors['secondary'], fg=self.colors['text_light'],
                               font=('Segoe UI', 9, 'bold'), border=0,
                               padx=10, pady=5, cursor="hand2",
                               command=self.limpiar_filtros)
        btn_limpiar.grid(row=0, column=4, sticky="w")
        
    def mostrar_estadisticas(self, parent):
        """Muestra estadísticas rápidas de clientes"""
        stats_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        stats_frame.pack(fill="x", pady=(0, 20))
        
        stats = self.obtener_estadisticas_clientes()
        
        estadisticas = [
            ("Total Clientes", stats['total'], self.colors['primary']),
            ("Clientes Activos", stats['activos'], self.colors['success']),
            ("Nuevos (30 días)", stats['nuevos'], self.colors['accent']),
            ("Clientes VIP", stats['vip'], self.colors['warning'])
        ]
        
        for i, (titulo, valor, color) in enumerate(estadisticas):
            stat_card = tk.Frame(stats_frame, bg=self.colors['bg_card'],
                                relief="solid", bd=1, width=200, height=80)
            stat_card.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
            stat_card.pack_propagate(False)
            
            stats_frame.grid_columnconfigure(i, weight=1)
            
            valor_label = tk.Label(stat_card, text=str(valor),
                                  bg=self.colors['bg_card'], fg=color,
                                  font=('Segoe UI', 18, 'bold'))
            valor_label.pack(pady=(10, 2))
            
            titulo_label = tk.Label(stat_card, text=titulo,
                                   bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                   font=('Segoe UI', 9))
            titulo_label.pack()
            
    def crear_tabla_clientes(self, parent):
        """Crea la tabla principal de clientes"""
        tabla_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        tabla_frame.pack(fill="both", expand=True, pady=(0, 20), padx=20)
        
        tabla_title = tk.Label(tabla_frame, text="Lista de Clientes",
                              bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 14, 'bold'))
        tabla_title.pack(pady=(15, 10))
        
        tree_frame = tk.Frame(tabla_frame, bg=self.colors['bg_card'])
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        columns = ("ID", "Nombre Completo", "Cédula", "Teléfono", "Email", 
                  "Última Visita", "Puntos", "Estado")
        
        self.clientes_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        column_configs = {
            "ID": {"width": 50, "anchor": "center"},
            "Nombre Completo": {"width": 200, "anchor": "w"},
            "Cédula": {"width": 120, "anchor": "center"},
            "Teléfono": {"width": 100, "anchor": "center"},
            "Email": {"width": 180, "anchor": "w"},
            "Última Visita": {"width": 100, "anchor": "center"},
            "Puntos": {"width": 80, "anchor": "center"},
            "Estado": {"width": 100, "anchor": "center"}
        }
        
        for col in columns:
            self.clientes_tree.heading(col, text=col)
            config = column_configs.get(col, {"width": 100, "anchor": "center"})
            self.clientes_tree.column(col, width=config["width"], anchor=config["anchor"])
        
        scrollbar_v = ttk.Scrollbar(tree_frame, orient="vertical", command=self.clientes_tree.yview)
        scrollbar_h = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.clientes_tree.xview)
        
        self.clientes_tree.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)
        
        self.clientes_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_v.grid(row=0, column=1, sticky="ns")
        scrollbar_h.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        self.clientes_tree.bind('<Double-1>', self.editar_cliente)
        self.clientes_tree.bind('<Button-3>', self.mostrar_menu_contextual)
        
    def crear_panel_acciones(self, parent):
        """Crea el panel de acciones para clientes seleccionados"""
        acciones_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        acciones_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        acciones_title = tk.Label(acciones_frame, text="Acciones Rápidas",
                                 bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                 font=('Segoe UI', 12, 'bold'))
        acciones_title.pack(pady=(15, 10))
        
        botones_frame = tk.Frame(acciones_frame, bg=self.colors['bg_card'])
        botones_frame.pack(pady=(0, 15))
        
        botones = [
            ("Editar", self.colors['warning'], self.editar_cliente_seleccionado),
            ("Ver Historial", self.colors['primary'], self.ver_historial_cliente),
            ("Llamar", self.colors['success'], self.llamar_cliente),
            ("Marcar VIP", self.colors['warning'], self.marcar_vip)
        ]
        
        for i, (texto, color, comando) in enumerate(botones):
            btn = tk.Button(botones_frame, text=texto,
                           bg=color, fg=self.colors['text_light'],
                           font=('Segoe UI', 10, 'bold'), border=0,
                           padx=12, pady=6, cursor="hand2",
                           command=comando)
            btn.grid(row=0, column=i, padx=5)
            
    def obtener_estadisticas_clientes(self):
        """Obtiene estadísticas de clientes"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT COUNT(*) FROM clientes')
            total = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT COUNT(DISTINCT c.id) FROM clientes c
                JOIN citas ci ON c.id = ci.cliente_id
                WHERE ci.fecha_cita >= date('now', '-6 months')
            ''')
            activos = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM clientes WHERE fecha_registro >= date("now", "-30 days")')
            nuevos = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM clientes WHERE puntos_fidelidad >= 500')
            vip = cursor.fetchone()[0]
            
            return {'total': total, 'activos': activos, 'nuevos': nuevos, 'vip': vip}
        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {'total': 0, 'activos': 0, 'nuevos': 0, 'vip': 0}
        finally:
            conn.close()

                
    def obtener_clientes(self, filtros=None):
        """Obtiene clientes con filtros opcionales"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            query = '''
                SELECT c.id, c.nombre, c.apellidos, c.cedula, c.telefono, c.email,
                       MAX(ci.fecha_cita) as ultima_visita, c.puntos_fidelidad,
                       CASE 
                           WHEN c.puntos_fidelidad >= 500 THEN 'VIP'
                           WHEN c.fecha_registro >= date('now', '-30 days') THEN 'Nuevo'
                           WHEN MAX(ci.fecha_cita) >= date('now', '-6 months') THEN 'Activo'
                           ELSE 'Inactivo'
                       END as estado
                FROM clientes c
                LEFT JOIN citas ci ON c.id = ci.cliente_id
                WHERE 1=1
            '''
            params = []
            
            if filtros:
                if filtros.get('busqueda'):
                    query += ' AND (c.nombre LIKE ? OR c.apellidos LIKE ? OR c.cedula LIKE ? OR c.email LIKE ?)'
                    busqueda = f"%{filtros['busqueda']}%"
                    params.extend([busqueda, busqueda, busqueda, busqueda])
                    
                if filtros.get('estado') and filtros['estado'] != 'Todos':
                    if filtros['estado'] == 'VIP':
                        query += ' AND c.puntos_fidelidad >= 500'
                    elif filtros['estado'] == 'Nuevos':
                        query += " AND c.fecha_registro >= date('now', '-30 days')"
                    elif filtros['estado'] == 'Activos':
                        query += " AND MAX(ci.fecha_cita) >= date('now', '-6 months')"
                    elif filtros['estado'] == 'Inactivos':
                        query += " AND (MAX(ci.fecha_cita) < date('now', '-6 months') OR MAX(ci.fecha_cita) IS NULL)"
            
            query += ' GROUP BY c.id ORDER BY c.nombre, c.apellidos'
            
            cursor.execute(query, params)
            return cursor.fetchall()
            
        except Exception as e:
            print(f"Error obteniendo clientes: {e}")
            return []
        finally:
            conn.close()
            
    def actualizar_tabla(self):
        """Actualiza la tabla de clientes"""
        if not self.clientes_tree:
            return
            
        for item in self.clientes_tree.get_children():
            self.clientes_tree.delete(item)
            
        filtros = {}
        if self.buscar_var and self.buscar_var.get():
            filtros['busqueda'] = self.buscar_var.get()
        if self.filtro_estado and self.filtro_estado.get():
            filtros['estado'] = self.filtro_estado.get()
            
        clientes = self.obtener_clientes(filtros)
        
        for cliente in clientes:
            nombre_completo = f"{cliente[1]} {cliente[2]}"
            ultima_visita = "Nunca"
            if cliente[6]:
                try:
                    fecha = datetime.strptime(cliente[6], '%Y-%m-%d %H:%M:%S')
                    ultima_visita = fecha.strftime('%d/%m/%Y')
                except:
                    ultima_visita = cliente[6][:10] if cliente[6] else "Nunca"
            
            self.clientes_tree.insert("", "end", values=(
                cliente[0], nombre_completo, cliente[3], cliente[4],
                cliente[5], ultima_visita, cliente[7], cliente[8]
            ))
                
    def filtrar_clientes(self, *args):
        """Filtra clientes según los criterios seleccionados"""
        self.actualizar_tabla()
        
    def limpiar_filtros(self):
        """Limpia todos los filtros"""
        if self.buscar_var:
            self.buscar_var.set('')
        if self.filtro_estado:
            self.filtro_estado.set('Todos')
        self.actualizar_tabla()
        
    def nuevo_cliente(self):
        """Abre el formulario para crear un nuevo cliente O usuario según el contexto"""
        titulo_ventana = self.ventana.winfo_toplevel().title() if hasattr(self, 'ventana') else ""
        
        if "Usuario" in titulo_ventana or "GESTIÓN DE USUARIOS" in str(self.__dict__.get('parent', '')):
            self.abrir_formulario_usuario()
        else:
            self.abrir_formulario_cliente()
    
    def abrir_formulario_usuario(self, usuario_id=None):
        """Abre el formulario de usuario para crear/editar"""
        ventana = tk.Toplevel()
        ventana.title("Nuevo Usuario" if not usuario_id else "Editar Usuario")
        ventana.geometry("600x500")
        ventana.transient()
        ventana.grab_set()
        
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 300
        y = (ventana.winfo_screenheight() // 2) - 250
        ventana.geometry(f"600x500+{x}+{y}")
        
        FormularioUsuario(ventana, self.db, self.colors, usuario_id, self.actualizar_tabla)
        
    def editar_cliente(self, event=None):
        """Edita el cliente seleccionado"""
        selection = self.clientes_tree.selection()
        if selection:
            item = self.clientes_tree.item(selection[0])
            cliente_id = item['values'][0]
            self.abrir_formulario_cliente(cliente_id)
            
    def editar_cliente_seleccionado(self):
        """Edita el cliente seleccionado (botón)"""
        selection = self.clientes_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un cliente para editar")
            return
        self.editar_cliente()
        
    def abrir_formulario_cliente(self, cliente_id=None):
        """Abre el formulario de cliente para crear/editar"""
        ventana = tk.Toplevel()
        ventana.title("Nuevo Cliente" if not cliente_id else "Editar Cliente")
        ventana.geometry("700x600")
        ventana.transient()
        ventana.grab_set()
        
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 350
        y = (ventana.winfo_screenheight() // 2) - 300
        ventana.geometry(f"700x600+{x}+{y}")
        
        FormularioCliente(ventana, self.db, self.colors, cliente_id, self.actualizar_tabla)
        
    def ver_vehiculos(self):
        """Muestra los vehículos del cliente seleccionado"""
        selection = self.clientes_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un cliente")
            return
            
        item = self.clientes_tree.item(selection[0])
        cliente_id = item['values'][0]
        cliente_nombre = item['values'][1]
        
        messagebox.showinfo("Vehículos", f"Vehículos de {cliente_nombre}\n(Función en desarrollo)")
        
    def ver_historial_cliente(self):
        """Muestra el historial del cliente seleccionado"""
        selection = self.clientes_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un cliente")
            return
            
        item = self.clientes_tree.item(selection[0])
        cliente_id = item['values'][0]
        cliente_nombre = item['values'][1]
        
        self.abrir_ventana_historial(cliente_id, cliente_nombre)
        
    def abrir_ventana_historial(self, cliente_id, cliente_nombre):
        """Abre ventana del historial del cliente"""
        ventana = tk.Toplevel()
        ventana.title(f"Historial de {cliente_nombre}")
        ventana.geometry("800x500")
        ventana.transient()
        ventana.grab_set()
        
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 400
        y = (ventana.winfo_screenheight() // 2) - 250
        ventana.geometry(f"800x500+{x}+{y}")
        
        HistorialCliente(ventana, self.db, self.colors, cliente_id, cliente_nombre)
        
    def llamar_cliente(self):
        """Muestra información para llamar al cliente"""
        selection = self.clientes_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un cliente")
            return
            
        item = self.clientes_tree.item(selection[0])
        cliente_nombre = item['values'][1]
        telefono = item['values'][3]
        
        messagebox.showinfo("Llamar Cliente", 
                           f"Cliente: {cliente_nombre}\nTeléfono: {telefono}")
        
    def marcar_vip(self):
        """Marca/desmarca al cliente como VIP"""
        selection = self.clientes_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un cliente")
            return
            
        item = self.clientes_tree.item(selection[0])
        cliente_id = item['values'][0]
        cliente_nombre = item['values'][1]
        puntos_actuales = item['values'][6]
        
        if puntos_actuales >= 500:
            respuesta = messagebox.askyesno("Quitar VIP", 
                                           f"¿Quitar estado VIP a {cliente_nombre}?")
            if respuesta:
                self.actualizar_puntos_cliente(cliente_id, 499)
        else:
            respuesta = messagebox.askyesno("Marcar VIP", 
                                           f"¿Marcar a {cliente_nombre} como VIP?")
            if respuesta:
                self.actualizar_puntos_cliente(cliente_id, 500)
                
    def actualizar_puntos_cliente(self, cliente_id, nuevos_puntos):
        """Actualiza los puntos de fidelidad del cliente"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE clientes SET puntos_fidelidad = ? WHERE id = ?', 
                          (nuevos_puntos, cliente_id))
            conn.commit()
            messagebox.showinfo("Éxito", f"Puntos actualizados a {nuevos_puntos}")
            self.actualizar_tabla()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudieron actualizar los puntos: {str(e)}")
        finally:
            conn.close()
            
    def mostrar_menu_contextual(self, event):
        """Muestra menú contextual al hacer clic derecho"""
        item = self.clientes_tree.identify_row(event.y)
        if item:
            self.clientes_tree.selection_set(item)
            
            menu = tk.Menu(self.clientes_tree, tearoff=0)
            menu.add_command(label="Editar", command=self.editar_cliente_seleccionado)
            menu.add_command(label="Ver Historial", command=self.ver_historial_cliente)
            menu.add_command(label="Llamar", command=self.llamar_cliente)
            menu.add_command(label="Marcar VIP", command=self.marcar_vip)
            
            menu.post(event.x_root, event.y_root)


class FormularioCliente:
    """Formulario para crear/editar clientes"""
    def __init__(self, ventana, db, colors, cliente_id=None, callback_actualizar=None):
        self.ventana = ventana
        self.db = db
        self.colors = colors
        self.cliente_id = cliente_id
        self.callback_actualizar = callback_actualizar
        
        self.crear_interfaz()
        
        if cliente_id:
            self.cargar_datos_cliente()
            
    def crear_interfaz(self):
        """Crea la interfaz del formulario"""
        titulo = "Editar Cliente" if self.cliente_id else "Nuevo Cliente"
        title_label = tk.Label(self.ventana, text=titulo,
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(20, 30))
        
        main_frame = tk.Frame(self.ventana, bg=self.colors['bg_card'], relief="solid", bd=1)
        main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        self.crear_campos_formulario(main_frame)
        self.crear_botones_accion(main_frame)
        
    def crear_campos_formulario(self, parent):
        """Crea los campos del formulario"""
        campos_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        campos_frame.pack(fill="x", padx=30, pady=20)
        
        # Variables
        self.nombre_var = tk.StringVar()
        self.apellidos_var = tk.StringVar()
        self.cedula_var = tk.StringVar()
        self.telefono_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.puntos_var = tk.StringVar(value="0")
        
        campos = [
            ("Nombre *:", self.nombre_var),
            ("Apellidos *:", self.apellidos_var),
            ("Cédula *:", self.cedula_var),
            ("Teléfono *:", self.telefono_var),
            ("Email:", self.email_var),
            ("Puntos de Fidelidad:", self.puntos_var)
        ]
        
        for i, (label_text, variable) in enumerate(campos):
            tk.Label(campos_frame, text=label_text,
                    bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                    font=('Segoe UI', 10, 'bold')).grid(row=i, column=0, sticky="w", pady=5)
            
            entry = tk.Entry(campos_frame, textvariable=variable,
                           font=('Segoe UI', 10), width=40)
            entry.grid(row=i, column=1, sticky="ew", pady=5)
            
            # Validaciones específicas
            if "Cédula" in label_text:
                entry.bind('<KeyRelease>', self.validar_cedula)
            elif "Teléfono" in label_text:
                entry.bind('<KeyRelease>', self.validar_telefono)
            elif "Email" in label_text:
                entry.bind('<KeyRelease>', self.validar_email)
            elif "Puntos" in label_text:
                entry.bind('<KeyRelease>', self.validar_numero)
                
        # Dirección (campo de texto)
        tk.Label(campos_frame, text="Dirección:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=len(campos), column=0, sticky="nw", pady=5)
        
        self.direccion_text = tk.Text(campos_frame, height=3, width=40, font=('Segoe UI', 10))
        self.direccion_text.grid(row=len(campos), column=1, sticky="ew", pady=5)
        
        campos_frame.grid_columnconfigure(1, weight=1)
        
    def crear_botones_accion(self, parent):
        """Crea los botones de acción"""
        botones_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        botones_frame.pack(pady=30)
        
        btn_guardar = tk.Button(botones_frame, text="Guardar",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 12, 'bold'), border=0,
                               padx=25, pady=12, cursor="hand2",
                               command=self.guardar_cliente)
        btn_guardar.pack(side="left", padx=(0, 15))
        
        btn_cancelar = tk.Button(botones_frame, text="Cancelar",
                                bg=self.colors['danger'], fg=self.colors['text_light'],
                                font=('Segoe UI', 12, 'bold'), border=0,
                                padx=25, pady=12, cursor="hand2",
                                command=self.ventana.destroy)
        btn_cancelar.pack(side="left")
        
    def validar_cedula(self, event):
        """Valida el formato de cédula"""
        cedula = event.widget.get()
        nuevo_valor = re.sub(r'[^\d-]', '', cedula)
        if nuevo_valor != cedula:
            event.widget.delete(0, tk.END)
            event.widget.insert(0, nuevo_valor)
            
    def validar_telefono(self, event):
        """Valida el formato de teléfono"""
        telefono = event.widget.get()
        nuevo_valor = re.sub(r'[^\d-]', '', telefono)
        if nuevo_valor != telefono:
            event.widget.delete(0, tk.END)
            event.widget.insert(0, nuevo_valor)
            
    def validar_email(self, event):
        """Valida el formato básico de email"""
        email = event.widget.get()
        if email and '@' in email:
            patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(patron, email):
                event.widget.config(bg='#ffebee')
            else:
                event.widget.config(bg='white')
        else:
            event.widget.config(bg='white')
            
    def validar_numero(self, event):
        """Valida que el campo contenga solo números"""
        valor = event.widget.get()
        if valor:
            try:
                int(valor)
                event.widget.config(bg='white')
            except ValueError:
                nuevo_valor = re.sub(r'[^\d]', '', valor)
                event.widget.delete(0, tk.END)
                event.widget.insert(0, nuevo_valor)
                
    def cargar_datos_cliente(self):
        """Carga los datos del cliente para edición"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT nombre, apellidos, cedula, telefono, email, direccion, puntos_fidelidad
                FROM clientes WHERE id = ?
            ''', (self.cliente_id,))
            
            cliente = cursor.fetchone()
            if cliente:
                self.nombre_var.set(cliente[0] or '')
                self.apellidos_var.set(cliente[1] or '')
                self.cedula_var.set(cliente[2] or '')
                self.telefono_var.set(cliente[3] or '')
                self.email_var.set(cliente[4] or '')
                self.puntos_var.set(str(cliente[6]) if cliente[6] else '0')
                
                if cliente[5]:
                    self.direccion_text.delete(1.0, tk.END)
                    self.direccion_text.insert(1.0, cliente[5])
                    
        except Exception as e:
            print(f"Error cargando cliente: {e}")
            messagebox.showerror("Error", "No se pudo cargar la información del cliente")
        finally:
            conn.close()
            
    def validar_campos(self):
        """Valida los campos obligatorios"""
        errores = []
        
        if not self.nombre_var.get().strip():
            errores.append("Nombre es obligatorio")
        if not self.apellidos_var.get().strip():
            errores.append("Apellidos son obligatorios")
        if not self.cedula_var.get().strip():
            errores.append("Cédula es obligatoria")
        if not self.telefono_var.get().strip():
            errores.append("Teléfono es obligatorio")
            
        # Validar formato de email si se proporciona
        email = self.email_var.get().strip()
        if email:
            patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(patron, email):
                errores.append("Formato de email inválido")
                
        # Validar que cédula no esté duplicada
        if self.cedula_duplicada():
            errores.append("Ya existe un cliente con esta cédula")
            
        return errores
        
    def cedula_duplicada(self):
        """Verifica si la cédula ya existe"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.cliente_id:
                cursor.execute('SELECT id FROM clientes WHERE cedula = ? AND id != ?', 
                             (self.cedula_var.get().strip(), self.cliente_id))
            else:
                cursor.execute('SELECT id FROM clientes WHERE cedula = ?', 
                             (self.cedula_var.get().strip(),))
                
            return cursor.fetchone() is not None
        except Exception as e:
            print(f"Error verificando cédula: {e}")
            return False
        finally:
            conn.close()
            
    def guardar_cliente(self):
        """Guarda el cliente en la base de datos"""
        errores = self.validar_campos()
        if errores:
            messagebox.showerror("Errores de Validación", "\n".join(errores))
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            direccion = self.direccion_text.get(1.0, tk.END).strip()
            
            datos = (
                self.nombre_var.get().strip(),
                self.apellidos_var.get().strip(),
                self.cedula_var.get().strip(),
                self.telefono_var.get().strip(),
                self.email_var.get().strip() or None,
                direccion if direccion else None,
                int(self.puntos_var.get()) if self.puntos_var.get() else 0
            )
            
            if self.cliente_id:
                cursor.execute('''
                    UPDATE clientes SET
                        nombre = ?, apellidos = ?, cedula = ?, telefono = ?,
                        email = ?, direccion = ?, puntos_fidelidad = ?
                    WHERE id = ?
                ''', datos + (self.cliente_id,))
                mensaje = "Cliente actualizado correctamente"
            else:
                cursor.execute('''
                    INSERT INTO clientes (
                        nombre, apellidos, cedula, telefono, email, direccion,
                        puntos_fidelidad, fecha_registro
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', datos + (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),))
                mensaje = "Cliente creado correctamente"
                
            conn.commit()
            messagebox.showinfo("Éxito", mensaje)
            
            if self.callback_actualizar:
                self.callback_actualizar()
                
            self.ventana.destroy()
            
        except Exception as e:
            conn.rollback()
            print(f"Error guardando cliente: {e}")
            messagebox.showerror("Error", f"No se pudo guardar el cliente: {str(e)}")
        finally:
            conn.close()


class HistorialCliente:
    """Ventana para mostrar el historial del cliente"""
    def __init__(self, ventana, db, colors, cliente_id, cliente_nombre):
        self.ventana = ventana
        self.db = db
        self.colors = colors
        self.cliente_id = cliente_id
        self.cliente_nombre = cliente_nombre
        
        self.crear_interfaz()
        
    def crear_interfaz(self):
        """Crea la interfaz del historial"""
        title_label = tk.Label(self.ventana, text=f"Historial de {self.cliente_nombre}",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(20, 30))
        
        # Estadísticas del cliente
        self.mostrar_estadisticas_cliente()
        
        # Tabla de historial
        self.crear_tabla_historial()
        
    def mostrar_estadisticas_cliente(self):
        """Muestra estadísticas del cliente"""
        stats_frame = tk.Frame(self.ventana, bg=self.colors['bg_light'])
        stats_frame.pack(fill="x", pady=(0, 20), padx=20)
        
        stats = self.obtener_estadisticas_cliente()
        
        estadisticas = [
            ("Total Servicios", stats['total_servicios'], self.colors['primary']),
            ("Último Servicio", stats['ultimo_servicio'], self.colors['accent']),
            ("Gasto Total", f"₡{stats['gasto_total']:,}", self.colors['success'])
        ]
        
        for i, (titulo, valor, color) in enumerate(estadisticas):
            stat_card = tk.Frame(stats_frame, bg=self.colors['bg_card'],
                                relief="solid", bd=1, width=220, height=70)
            stat_card.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
            stat_card.pack_propagate(False)
            
            stats_frame.grid_columnconfigure(i, weight=1)
            
            valor_label = tk.Label(stat_card, text=str(valor),
                                  bg=self.colors['bg_card'], fg=color,
                                  font=('Segoe UI', 12, 'bold'))
            valor_label.pack(pady=(8, 2))
            
            titulo_label = tk.Label(stat_card, text=titulo,
                                   bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                   font=('Segoe UI', 9))
            titulo_label.pack()
            
    def crear_tabla_historial(self):
        """Crea la tabla de historial"""
        tabla_frame = tk.Frame(self.ventana, bg=self.colors['bg_card'], relief="solid", bd=1)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        tabla_title = tk.Label(tabla_frame, text="Historial de Servicios",
                              bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 14, 'bold'))
        tabla_title.pack(pady=(15, 10))
        
        columns = ("Fecha", "Servicio", "Estado", "Técnico", "Observaciones")
        historial_tree = ttk.Treeview(tabla_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            historial_tree.heading(col, text=col)
            if col == "Observaciones":
                historial_tree.column(col, width=200, anchor="w")
            else:
                historial_tree.column(col, width=120, anchor="center")
        
        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=historial_tree.yview)
        historial_tree.configure(yscrollcommand=scrollbar.set)
        
        historial_tree.pack(side="left", fill="both", expand=True, padx=20, pady=(0, 20))
        scrollbar.pack(side="right", fill="y", pady=(0, 20))
        
        self.cargar_historial(historial_tree)
        
    def obtener_estadisticas_cliente(self):
        """Obtiene estadísticas del cliente"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT COUNT(*) FROM citas 
                WHERE cliente_id = ? AND estado = 'completada'
            ''', (self.cliente_id,))
            total_servicios = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT MAX(fecha_cita) FROM citas 
                WHERE cliente_id = ? AND estado = 'completada'
            ''', (self.cliente_id,))
            ultimo = cursor.fetchone()[0]
            ultimo_servicio = "Nunca"
            if ultimo:
                try:
                    fecha = datetime.strptime(ultimo, '%Y-%m-%d %H:%M:%S')
                    ultimo_servicio = fecha.strftime('%d/%m/%Y')
                except:
                    ultimo_servicio = ultimo[:10] if ultimo else "Nunca"
            
            gasto_total = total_servicios * 15000  # Estimado
            
            return {
                'total_servicios': total_servicios,
                'ultimo_servicio': ultimo_servicio,
                'gasto_total': gasto_total
            }
        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {'total_servicios': 0, 'ultimo_servicio': "Nunca", 'gasto_total': 0}
        finally:
            conn.close()
            
    def cargar_historial(self, tree):
        """Carga el historial del cliente"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT c.fecha_cita, s.nombre, c.estado, c.tecnico, c.observaciones
                FROM citas c
                JOIN servicios s ON c.servicio_id = s.id
                WHERE c.cliente_id = ?
                ORDER BY c.fecha_cita DESC
            ''', (self.cliente_id,))
            
            for cita in cursor.fetchall():
                fecha = cita[0][:16] if cita[0] else "N/A"
                estado = cita[2].replace('_', ' ').title()
                tecnico = cita[3] if cita[3] else "Sin asignar"
                observaciones = cita[4] if cita[4] else ""
                
                tree.insert("", "end", values=(
                    fecha, cita[1], estado, tecnico, observaciones
                ))
                
        except Exception as e:
            print(f"Error cargando historial: {e}")
        finally:
            conn.close()
    
class FormularioUsuario:
    """Formulario para crear/editar usuarios"""
    def __init__(self, ventana, db, colors, usuario_id=None, callback_actualizar=None):
        self.ventana = ventana
        self.db = db
        self.colors = colors
        self.usuario_id = usuario_id
        self.callback_actualizar = callback_actualizar
        
        self.crear_interfaz()
        
        if usuario_id:
            self.cargar_datos_usuario()
            
    def crear_interfaz(self):
        """Crea la interfaz del formulario"""
        titulo = "Editar Usuario" if self.usuario_id else "Nuevo Usuario"
        title_label = tk.Label(self.ventana, text=titulo,
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(20, 30))
        
        main_frame = tk.Frame(self.ventana, bg=self.colors['bg_card'], relief="solid", bd=1)
        main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        self.crear_campos_formulario(main_frame)
        self.crear_botones_accion(main_frame)
        
    def crear_campos_formulario(self, parent):
        """Crea los campos del formulario"""
        campos_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        campos_frame.pack(fill="x", padx=30, pady=20)
        
        # Variables
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.confirm_password_var = tk.StringVar()
        self.nombre_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.telefono_var = tk.StringVar()
        self.tipo_var = tk.StringVar(value="cliente")
        
        campos = [
            ("Usuario *:", self.username_var),
            ("Contraseña *:", self.password_var, "password"),
            ("Confirmar Contraseña *:", self.confirm_password_var, "password"),
            ("Nombre Completo *:", self.nombre_var),
            ("Email:", self.email_var),
            ("Teléfono:", self.telefono_var)
        ]
        
        for i, campo_info in enumerate(campos):
            label_text = campo_info[0]
            variable = campo_info[1]
            tipo = campo_info[2] if len(campo_info) > 2 else "normal"
            
            tk.Label(campos_frame, text=label_text,
                    bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                    font=('Segoe UI', 10, 'bold')).grid(row=i, column=0, sticky="w", pady=5)
            
            if tipo == "password":
                entry = tk.Entry(campos_frame, textvariable=variable,
                               font=('Segoe UI', 10), width=40, show="*")
            else:
                entry = tk.Entry(campos_frame, textvariable=variable,
                               font=('Segoe UI', 10), width=40)
            entry.grid(row=i, column=1, sticky="ew", pady=5)
            
        # Tipo de usuario
        tk.Label(campos_frame, text="Tipo de Usuario *:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=len(campos), column=0, sticky="w", pady=5)
        
        from tkinter import ttk
        self.tipo_combo = ttk.Combobox(campos_frame, textvariable=self.tipo_var,
                                      font=('Segoe UI', 10), width=37)
        self.tipo_combo['values'] = ['cliente', 'administrador']
        self.tipo_combo.grid(row=len(campos), column=1, sticky="ew", pady=5)
        
        campos_frame.grid_columnconfigure(1, weight=1)
        
    def crear_botones_accion(self, parent):
        """Crea los botones de acción"""
        botones_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        botones_frame.pack(pady=30)
        
        btn_guardar = tk.Button(botones_frame, text="Guardar",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 12, 'bold'), border=0,
                               padx=25, pady=12, cursor="hand2",
                               command=self.guardar_usuario)
        btn_guardar.pack(side="left", padx=(0, 15))
        
        btn_cancelar = tk.Button(botones_frame, text="Cancelar",
                                bg=self.colors['danger'], fg=self.colors['text_light'],
                                font=('Segoe UI', 12, 'bold'), border=0,
                                padx=25, pady=12, cursor="hand2",
                                command=self.ventana.destroy)
        btn_cancelar.pack(side="left")
        
    def validar_campos(self):
        """Valida los campos obligatorios"""
        errores = []
        
        if not self.username_var.get().strip():
            errores.append("Usuario es obligatorio")
        if not self.password_var.get() and not self.usuario_id:
            errores.append("Contraseña es obligatoria")
        if self.password_var.get() != self.confirm_password_var.get():
            errores.append("Las contraseñas no coinciden")
        if not self.nombre_var.get().strip():
            errores.append("Nombre es obligatorio")
            
        # Validar que usuario no esté duplicado
        if self.usuario_duplicado():
            errores.append("Ya existe un usuario con este nombre")
            
        return errores
        
    def usuario_duplicado(self):
        """Verifica si el usuario ya existe"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.usuario_id:
                cursor.execute('SELECT id FROM usuarios WHERE username = ? AND id != ?', 
                             (self.username_var.get().strip(), self.usuario_id))
            else:
                cursor.execute('SELECT id FROM usuarios WHERE username = ?', 
                             (self.username_var.get().strip(),))
                
            return cursor.fetchone() is not None
        except Exception as e:
            print(f"Error verificando usuario: {e}")
            return False
        finally:
            conn.close()
            
    def guardar_usuario(self):
        """Guarda el usuario en la base de datos"""
        errores = self.validar_campos()
        if errores:
            from tkinter import messagebox
            messagebox.showerror("Errores de Validación", "\n".join(errores))
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            datos = (
                self.username_var.get().strip(),
                self.nombre_var.get().strip(),
                self.email_var.get().strip() or None,
                self.telefono_var.get().strip() or None,
                self.tipo_var.get()
            )
            
            if self.usuario_id:
                # Actualizar usuario existente
                if self.password_var.get():
                    password_hash = self.db.hash_password(self.password_var.get())
                    cursor.execute('''
                        UPDATE usuarios SET
                            username = ?, nombre = ?, email = ?, telefono = ?, tipo = ?, password = ?
                        WHERE id = ?
                    ''', datos + (password_hash, self.usuario_id))
                else:
                    cursor.execute('''
                        UPDATE usuarios SET
                            username = ?, nombre = ?, email = ?, telefono = ?, tipo = ?
                        WHERE id = ?
                    ''', datos + (self.usuario_id,))
                mensaje = "Usuario actualizado correctamente"
            else:
                # Crear nuevo usuario
                password_hash = self.db.hash_password(self.password_var.get())
                cursor.execute('''
                    INSERT INTO usuarios (username, password, nombre, email, telefono, tipo)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (datos[0], password_hash, datos[1], datos[2], datos[3], datos[4]))
                mensaje = "Usuario creado correctamente"
                
            conn.commit()
            from tkinter import messagebox
            messagebox.showinfo("Éxito", mensaje)
            
            if self.callback_actualizar:
                self.callback_actualizar()
                
            self.ventana.destroy()
            
        except Exception as e:
            conn.rollback()
            print(f"Error guardando usuario: {e}")
            from tkinter import messagebox
            messagebox.showerror("Error", f"No se pudo guardar el usuario: {str(e)}")
        finally:
            conn.close()
            
    def cargar_datos_usuario(self):
        """Carga los datos del usuario para edición"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT username, nombre, email, telefono, tipo
                FROM usuarios WHERE id = ?
            ''', (self.usuario_id,))
            
            usuario = cursor.fetchone()
            if usuario:
                self.username_var.set(usuario[0] or '')
                self.nombre_var.set(usuario[1] or '')
                self.email_var.set(usuario[2] or '')
                self.telefono_var.set(usuario[3] or '')
                self.tipo_var.set(usuario[4] or 'cliente')
                    
        except Exception as e:
            print(f"Error cargando usuario: {e}")
            from tkinter import messagebox
            messagebox.showerror("Error", "No se pudo cargar la información del usuario")
        finally:
            conn.close()

