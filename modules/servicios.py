# modules/servicios.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class ServiciosManager:
    def __init__(self, db, colors):  # Cambiado de db_manager a db
        self.db = db
        self.colors = colors
        
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz principal de gestión de servicios"""
        # Título
        title_label = tk.Label(parent, text="GESTIÓN DE SERVICIOS",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(pady=(0, 30))
        
        # Botones de acción
        self.crear_botones_accion(parent)
        
        # Frame principal dividido
        main_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        main_frame.pack(fill="both", expand=True, pady=20)
        
        # Panel principal - Lista de servicios
        self.crear_panel_servicios(main_frame)
        
    def crear_botones_accion(self, parent):
        """Crea los botones de acción principales"""
        actions_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        actions_frame.pack(fill="x", pady=(0, 20))
        
        btn_nuevo = tk.Button(actions_frame, text="Nuevo Servicio",
                             bg=self.colors['success'], fg=self.colors['text_light'],
                             font=('Segoe UI', 11, 'bold'), border=0,
                             padx=20, pady=10, cursor="hand2",
                             command=self.nuevo_servicio)
        btn_nuevo.pack(side="left", padx=(0, 15))
        
        btn_editar = tk.Button(actions_frame, text="Editar Servicio",
                              bg=self.colors['warning'], fg=self.colors['text_light'],
                              font=('Segoe UI', 11, 'bold'), border=0,
                              padx=20, pady=10, cursor="hand2",
                              command=self.editar_servicio)
        btn_editar.pack(side="left", padx=(0, 15))
        
        btn_eliminar = tk.Button(actions_frame, text="Eliminar Servicio",
                                bg=self.colors['danger'], fg=self.colors['text_light'],
                                font=('Segoe UI', 11, 'bold'), border=0,
                                padx=20, pady=10, cursor="hand2",
                                command=self.eliminar_servicio)
        btn_eliminar.pack(side="left", padx=(0, 15))
        
        btn_activar = tk.Button(actions_frame, text="Activar/Desactivar",
                               bg=self.colors['accent'], fg=self.colors['text_light'],
                               font=('Segoe UI', 11, 'bold'), border=0,
                               padx=20, pady=10, cursor="hand2",
                               command=self.toggle_servicio)
        btn_activar.pack(side="left")
        
    def crear_panel_servicios(self, parent):
        """Crea el panel principal de servicios"""
        panel_frame = tk.Frame(parent, bg=self.colors['bg_card'], 
                              relief="solid", bd=1)
        panel_frame.pack(fill="both", expand=True, padx=20)
        
        # Título del panel
        panel_title = tk.Label(panel_frame, text="Lista de Servicios",
                              bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        panel_title.pack(pady=(20, 15))
        
        # Barra de búsqueda
        self.crear_barra_busqueda(panel_frame)
        
        # Tabla de servicios
        self.crear_tabla_servicios(panel_frame)
        
        # Información adicional
        self.crear_info_adicional(panel_frame)
        
    def crear_barra_busqueda(self, parent):
        """Crea la barra de búsqueda"""
        search_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        search_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        search_label = tk.Label(search_frame, text="Buscar servicio:",
                               bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                               font=('Segoe UI', 10, 'bold'))
        search_label.pack(side="left")
        
        self.search_entry = tk.Entry(search_frame, font=('Segoe UI', 10), width=30)
        self.search_entry.pack(side="left", padx=(10, 0))
        
        btn_buscar = tk.Button(search_frame, text="Buscar",
                              bg=self.colors['accent'], fg=self.colors['text_light'],
                              font=('Segoe UI', 9, 'bold'), border=0,
                              padx=15, pady=5, cursor="hand2",
                              command=self.buscar_servicios)
        btn_buscar.pack(side="left", padx=(10, 0))
        
        btn_limpiar = tk.Button(search_frame, text="Limpiar",
                               bg=self.colors['secondary'], fg=self.colors['text_light'],
                               font=('Segoe UI', 9, 'bold'), border=0,
                               padx=15, pady=5, cursor="hand2",
                               command=self.limpiar_busqueda)
        btn_limpiar.pack(side="left", padx=(5, 0))
        
        # Bind Enter para buscar
        self.search_entry.bind('<Return>', lambda e: self.buscar_servicios())
        
    def crear_tabla_servicios(self, parent):
        """Crea la tabla de servicios"""
        table_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Definir columnas
        columns = ('ID', 'Nombre', 'Descripción', 'Precio', 'Duración (min)', 'Estado')
        self.servicios_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)
        
        # Configurar columnas
        column_widths = {'ID': 50, 'Nombre': 150, 'Descripción': 200, 'Precio': 100, 'Duración (min)': 120, 'Estado': 80}
        
        for col in columns:
            self.servicios_tree.heading(col, text=col)
            self.servicios_tree.column(col, width=column_widths[col], anchor='center')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.servicios_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.servicios_tree.xview)
        
        self.servicios_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack elementos
        self.servicios_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        # Configurar grid weights
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Cargar datos iniciales
        self.cargar_servicios()
        
        # Bind doble click para editar
        self.servicios_tree.bind('<Double-1>', self.on_double_click)
        
    def crear_info_adicional(self, parent):
        """Crea el panel de información adicional"""
        info_frame = tk.Frame(parent, bg=self.colors['bg_light'], relief="solid", bd=1)
        info_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        info_title = tk.Label(info_frame, text="Información del Servicio Seleccionado",
                             bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                             font=('Segoe UI', 12, 'bold'))
        info_title.pack(pady=(10, 5))
        
        self.info_text = tk.Text(info_frame, height=4, font=('Segoe UI', 9),
                                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                state='disabled', wrap='word')
        self.info_text.pack(fill="x", padx=10, pady=(0, 10))
        
        # Bind selección de la tabla
        self.servicios_tree.bind('<<TreeviewSelect>>', self.mostrar_info_servicio)
        
    def cargar_servicios(self, filtro=None):
        """Carga los servicios en la tabla"""
        # Limpiar tabla
        for item in self.servicios_tree.get_children():
            self.servicios_tree.delete(item)
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if filtro:
                cursor.execute('''
                    SELECT id, nombre, descripcion, precio, duracion_estimada, activo
                    FROM servicios 
                    WHERE nombre LIKE ? OR descripcion LIKE ?
                    ORDER BY nombre
                ''', (f'%{filtro}%', f'%{filtro}%'))
            else:
                cursor.execute('''
                    SELECT id, nombre, descripcion, precio, duracion_estimada, activo
                    FROM servicios 
                    ORDER BY nombre
                ''')
            
            for row in cursor.fetchall():
                estado = "Activo" if row[5] else "Inactivo"
                descripcion_corta = row[2][:30] + "..." if len(row[2]) > 30 else row[2]
                precio_formato = f"₡{row[3]:,}" if row[3] else "₡0"
                
                self.servicios_tree.insert('', 'end', values=(
                    row[0], row[1], descripcion_corta, precio_formato, row[4], estado
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar servicios: {e}")
        finally:
            conn.close()
            
    def buscar_servicios(self):
        """Busca servicios según el filtro"""
        filtro = self.search_entry.get().strip()
        self.cargar_servicios(filtro if filtro else None)
        
    def limpiar_busqueda(self):
        """Limpia la búsqueda y recarga todos los servicios"""
        self.search_entry.delete(0, tk.END)
        self.cargar_servicios()
        
    def mostrar_info_servicio(self, event):
        """Muestra información detallada del servicio seleccionado"""
        selection = self.servicios_tree.selection()
        if not selection:
            return
            
        item = self.servicios_tree.item(selection[0])
        servicio_id = item['values'][0]
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT nombre, descripcion, precio, duracion_estimada, activo
                FROM servicios 
                WHERE id = ?
            ''', (servicio_id,))
            
            row = cursor.fetchone()
            if row:
                estado = "Activo" if row[4] else "Inactivo"
                
                info_text = f"""Nombre: {row[0]}
Descripción: {row[1]}
Precio: ₡{row[2]:,}
Duración estimada: {row[3]} minutos
Estado: {estado}"""
                
                self.info_text.config(state='normal')
                self.info_text.delete(1.0, tk.END)
                self.info_text.insert(1.0, info_text)
                self.info_text.config(state='disabled')
                
        except Exception as e:
            print(f"Error mostrando info del servicio: {e}")
        finally:
            conn.close()
            
    def on_double_click(self, event):
        """Maneja el doble click en la tabla"""
        self.editar_servicio()
        
    def nuevo_servicio(self):
        """Abre ventana para crear nuevo servicio"""
        self.ventana_servicio()
        
    def editar_servicio(self):
        """Abre ventana para editar servicio seleccionado"""
        selection = self.servicios_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un servicio para editar")
            return
            
        item = self.servicios_tree.item(selection[0])
        servicio_id = item['values'][0]
        self.ventana_servicio(servicio_id)
        
    def ventana_servicio(self, servicio_id=None):
        """Ventana para crear/editar servicio"""
        ventana = tk.Toplevel()
        ventana.title("Nuevo Servicio" if not servicio_id else "Editar Servicio")
        ventana.geometry("500x450")
        ventana.transient()
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (250)
        y = (ventana.winfo_screenheight() // 2) - (225)
        ventana.geometry(f"500x450+{x}+{y}")
        
        # Frame principal
        main_frame = tk.Frame(ventana, bg=self.colors['bg_light'])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_text = "Nuevo Servicio" if not servicio_id else "Editar Servicio"
        title_label = tk.Label(main_frame, text=title_text,
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # Formulario
        form_frame = tk.Frame(main_frame, bg=self.colors['bg_card'], relief="solid", bd=1)
        form_frame.pack(fill="both", expand=True)
        
        # Campos del formulario
        entries = {}
        
        # Nombre
        tk.Label(form_frame, text="Nombre del servicio:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, sticky="w", 
                                                    padx=20, pady=(15, 5))
        
        entries['nombre'] = tk.Entry(form_frame, font=('Segoe UI', 10), width=40)
        entries['nombre'].grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        # Descripción
        tk.Label(form_frame, text="Descripción:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=2, column=0, sticky="w", 
                                                    padx=20, pady=(0, 5))
        
        entries['descripcion'] = tk.Text(form_frame, height=4, width=40, font=('Segoe UI', 10))
        entries['descripcion'].grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        # Precio
        tk.Label(form_frame, text="Precio (₡):",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=4, column=0, sticky="w", 
                                                    padx=20, pady=(0, 5))
        
        entries['precio'] = tk.Entry(form_frame, font=('Segoe UI', 10), width=40)
        entries['precio'].grid(row=5, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        # Duración
        tk.Label(form_frame, text="Duración estimada (minutos):",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=6, column=0, sticky="w", 
                                                    padx=20, pady=(0, 5))
        
        entries['duracion'] = tk.Entry(form_frame, font=('Segoe UI', 10), width=40)
        entries['duracion'].grid(row=7, column=0, sticky="ew", padx=20, pady=(0, 10))
            
        form_frame.grid_columnconfigure(0, weight=1)
        
        # Checkbox activo
        activo_var = tk.BooleanVar(value=True)
        activo_check = tk.Checkbutton(form_frame, text="Servicio activo",
                                     variable=activo_var, bg=self.colors['bg_card'],
                                     fg=self.colors['text_dark'], font=('Segoe UI', 10))
        activo_check.grid(row=8, column=0, sticky="w", padx=20, pady=10)
        
        # Cargar datos si es edición
        if servicio_id:
            self.cargar_datos_servicio(servicio_id, entries, activo_var)
            
        # Botones
        botones_frame = tk.Frame(form_frame, bg=self.colors['bg_card'])
        botones_frame.grid(row=9, column=0, pady=20)
        
        btn_guardar = tk.Button(botones_frame, text="Guardar",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 10, 'bold'), border=0,
                               padx=20, pady=8, cursor="hand2",
                               command=lambda: self.guardar_servicio(entries, activo_var, ventana, servicio_id))
        btn_guardar.pack(side="left", padx=(0, 10))
        
        btn_cancelar = tk.Button(botones_frame, text="Cancelar",
                                bg=self.colors['secondary'], fg=self.colors['text_light'],
                                font=('Segoe UI', 10, 'bold'), border=0,
                                padx=20, pady=8, cursor="hand2",
                                command=ventana.destroy)
        btn_cancelar.pack(side="left")
        
    def cargar_datos_servicio(self, servicio_id, entries, activo_var):
        """Carga los datos del servicio para edición"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT nombre, descripcion, precio, duracion_estimada, activo
                FROM servicios 
                WHERE id = ?
            ''', (servicio_id,))
            
            row = cursor.fetchone()
            if row:
                entries['nombre'].insert(0, row[0])
                entries['descripcion'].insert(1.0, row[1])
                entries['precio'].insert(0, str(row[2]))
                entries['duracion'].insert(0, str(row[3]))
                activo_var.set(bool(row[4]))
                
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando datos del servicio: {e}")
        finally:
            conn.close()
            
    def guardar_servicio(self, entries, activo_var, ventana, servicio_id=None):
        """Guarda el servicio (nuevo o editado)"""
        # Validar datos
        nombre = entries['nombre'].get().strip()
        descripcion = entries['descripcion'].get(1.0, tk.END).strip()
        precio_str = entries['precio'].get().strip()
        duracion_str = entries['duracion'].get().strip()
        activo = activo_var.get()
        
        if not all([nombre, descripcion, precio_str, duracion_str]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
            
        try:
            precio = float(precio_str)
            duracion = int(duracion_str)
            
            if precio < 0 or duracion < 0:
                raise ValueError("Los valores no pueden ser negativos")
                
        except ValueError:
            messagebox.showerror("Error", "Precio debe ser un número válido y duración debe ser un entero positivo")
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if servicio_id:  # Editar
                cursor.execute('''
                    UPDATE servicios 
                    SET nombre = ?, descripcion = ?, precio = ?, duracion_estimada = ?, activo = ?
                    WHERE id = ?
                ''', (nombre, descripcion, precio, duracion, activo, servicio_id))
                mensaje = "Servicio actualizado correctamente"
            else:  # Nuevo
                cursor.execute('''
                    INSERT INTO servicios (nombre, descripcion, precio, duracion_estimada, activo)
                    VALUES (?, ?, ?, ?, ?)
                ''', (nombre, descripcion, precio, duracion, activo))
                mensaje = "Servicio creado correctamente"
                
            conn.commit()
            messagebox.showinfo("Éxito", mensaje)
            ventana.destroy()
            self.cargar_servicios()  # Recargar tabla
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar servicio: {e}")
        finally:
            conn.close()
            
    def eliminar_servicio(self):
        """Elimina el servicio seleccionado"""
        selection = self.servicios_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un servicio para eliminar")
            return
            
        item = self.servicios_tree.item(selection[0])
        servicio_id = item['values'][0]
        servicio_nombre = item['values'][1]
        
        respuesta = messagebox.askyesno("Confirmar Eliminación", 
                                       f"¿Está seguro de eliminar el servicio '{servicio_nombre}'?\n\n"
                                       "Esta acción no se puede deshacer.")
        
        if not respuesta:
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Verificar si el servicio está siendo usado
            cursor.execute('SELECT COUNT(*) FROM detalle_ventas WHERE tipo = ? AND item_id = ?', ('servicio', servicio_id))
            ventas_count = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM citas WHERE servicio_id = ?', (servicio_id,))
            citas_count = cursor.fetchone()[0]
            
            if ventas_count > 0 or citas_count > 0:
                respuesta = messagebox.askyesno("Servicio en uso", 
                                               f"El servicio '{servicio_nombre}' está siendo usado en {ventas_count} ventas y {citas_count} citas.\n\n"
                                               "¿Desea desactivarlo en lugar de eliminarlo?")
                if respuesta:
                    cursor.execute('UPDATE servicios SET activo = 0 WHERE id = ?', (servicio_id,))
                    conn.commit()
                    messagebox.showinfo("Éxito", "Servicio desactivado correctamente")
                    self.cargar_servicios()
                return
            
            cursor.execute('DELETE FROM servicios WHERE id = ?', (servicio_id,))
            conn.commit()
            messagebox.showinfo("Éxito", "Servicio eliminado correctamente")
            self.cargar_servicios()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar servicio: {e}")
        finally:
            conn.close()
            
    def toggle_servicio(self):
        """Activa/desactiva el servicio seleccionado"""
        selection = self.servicios_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un servicio")
            return
            
        item = self.servicios_tree.item(selection[0])
        servicio_id = item['values'][0]
        servicio_nombre = item['values'][1]
        estado_actual = item['values'][5]
        
        nuevo_estado = not (estado_actual == "Activo")
        accion = "activar" if nuevo_estado else "desactivar"
        
        respuesta = messagebox.askyesno("Confirmar Cambio", 
                                       f"¿Está seguro de {accion} el servicio '{servicio_nombre}'?")
        
        if not respuesta:
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE servicios SET activo = ? WHERE id = ?', (nuevo_estado, servicio_id))
            conn.commit()
            mensaje = f"Servicio {'activado' if nuevo_estado else 'desactivado'} correctamente"
            messagebox.showinfo("Éxito", mensaje)
            self.cargar_servicios()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cambiar estado del servicio: {e}")
        finally:
            conn.close()