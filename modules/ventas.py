import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class VentasManager:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        self.productos_seleccionados = []
        self.servicios_seleccionados = []
        self.cliente_actual = None
        
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz principal de ventas"""
        title_label = tk.Label(parent, text="GESTIÓN DE VENTAS",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(pady=(0, 30))
        
        self.crear_botones_accion(parent)
        
        # Frame principal dividido
        main_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        main_frame.pack(fill="both", expand=True, pady=20)
        
        # Panel izquierdo - Selección de productos/servicios
        left_panel = tk.Frame(main_frame, bg=self.colors['bg_card'], 
                             relief="solid", bd=1, width=400)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Panel derecho - Carrito de compras
        right_panel = tk.Frame(main_frame, bg=self.colors['bg_card'],
                              relief="solid", bd=1)
        right_panel.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.crear_panel_productos(left_panel)
        self.crear_panel_carrito(right_panel)
        
    def crear_botones_accion(self, parent):
        """Crea los botones de acción principales"""
        actions_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        actions_frame.pack(fill="x", pady=(0, 20))
        
        btn_nueva_venta = tk.Button(actions_frame, text="Nueva Venta",
                                   bg=self.colors['success'], fg=self.colors['text_light'],
                                   font=('Segoe UI', 11, 'bold'), border=0,
                                   padx=20, pady=10, cursor="hand2",
                                   command=self.nueva_venta)
        btn_nueva_venta.pack(side="left", padx=(0, 15))
        
        btn_historial = tk.Button(actions_frame, text="Ver Historial",
                                 bg=self.colors['accent'], fg=self.colors['text_light'],
                                 font=('Segoe UI', 11, 'bold'), border=0,
                                 padx=20, pady=10, cursor="hand2",
                                 command=self.ver_historial_ventas)
        btn_historial.pack(side="left", padx=(0, 15))
        
        btn_buscar_cliente = tk.Button(actions_frame, text="Buscar Cliente",
                                      bg=self.colors['warning'], fg=self.colors['text_light'],
                                      font=('Segoe UI', 11, 'bold'), border=0,
                                      padx=20, pady=10, cursor="hand2",
                                      command=self.buscar_cliente)
        btn_buscar_cliente.pack(side="left")
        
    def crear_panel_productos(self, parent):
        """Crea el panel de selección de productos y servicios"""
        title_label = tk.Label(parent, text="Productos y Servicios",
                              bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 14, 'bold'))
        title_label.pack(pady=(20, 15))
        
        # Notebook para pestañas
        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Pestaña Productos
        productos_frame = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(productos_frame, text="Productos")
        
        # Pestaña Servicios
        servicios_frame = tk.Frame(notebook, bg=self.colors['bg_card'])
        notebook.add(servicios_frame, text="Servicios")
        
        self.crear_lista_productos(productos_frame)
        self.crear_lista_servicios(servicios_frame)
        
    def crear_lista_productos(self, parent):
        """Crea un buscador para filtrar y mostrar productos por nombre"""
        # Frame del buscador
        search_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        search_frame.pack(fill="x", padx=10, pady=(10, 5))

        search_label = tk.Label(search_frame, text="Buscar producto:",
                                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                font=('Segoe UI', 10))
        search_label.pack(side="left")

        search_entry = tk.Entry(search_frame, font=('Segoe UI', 10))
        search_entry.pack(side="left", fill="x", expand=True, padx=10)

        # Frame donde se mostrará el resultado
        result_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        result_frame.pack(fill="both", expand=True, padx=10, pady=10)

        def buscar_producto(event=None):
            # Limpiar resultados anteriores
            for widget in result_frame.winfo_children():
                widget.destroy()

            nombre = search_entry.get().strip().lower()
            if not nombre:
                return

            productos = self.obtener_productos()
            encontrados = [p for p in productos if nombre in p['nombre'].lower()]

            if encontrados:
                for producto in encontrados:
                    self.crear_item_producto(result_frame, producto)
            else:
                no_result_label = tk.Label(result_frame, text="Producto no encontrado",
                                       bg=self.colors['bg_card'], fg=self.colors['secondary'],
                                       font=('Segoe UI', 10, 'italic'))
                no_result_label.pack(pady=10)

    # Buscar al presionar Enter
        search_entry.bind("<Return>", buscar_producto)

        # Opcional: botón de búsqueda
        btn_buscar = tk.Button(search_frame, text="Buscar",
                            bg=self.colors['primary'], fg=self.colors['text_light'],
                            font=('Segoe UI', 9, 'bold'), border=0,
                            padx=10, pady=5, cursor="hand2",
                            command=buscar_producto)
        btn_buscar.pack(side="left", padx=5)

        
    def crear_item_producto(self, parent, producto):
        """Crea un item de producto"""
        item_frame = tk.Frame(parent, bg=self.colors['bg_light'], 
                             relief="solid", bd=1)
        item_frame.pack(fill="x", padx=5, pady=3)
        
        # Información del producto
        info_frame = tk.Frame(item_frame, bg=self.colors['bg_light'])
        info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        
        name_label = tk.Label(info_frame, text=producto['nombre'],
                             bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                             font=('Segoe UI', 10, 'bold'))
        name_label.pack(anchor="w")
        
        price_label = tk.Label(info_frame, text=f"₡{producto['precio_venta']:,}",
                              bg=self.colors['bg_light'], fg=self.colors['accent'],
                              font=('Segoe UI', 9))
        price_label.pack(anchor="w")
        
        stock_label = tk.Label(info_frame, text=f"Stock: {producto['stock']}",
                              bg=self.colors['bg_light'], fg=self.colors['secondary'],
                              font=('Segoe UI', 8))
        stock_label.pack(anchor="w")
        
        # Botón agregar
        btn_agregar = tk.Button(item_frame, text="Agregar",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 8, 'bold'), border=0,
                               padx=10, pady=5, cursor="hand2",
                               command=lambda p=producto: self.agregar_producto(p))
        btn_agregar.pack(side="right", padx=5, pady=5)
        
    def crear_lista_servicios(self, parent):
        """Crea un buscador para filtrar y mostrar servicios por nombre"""
        # Frame del buscador
        search_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        search_frame.pack(fill="x", padx=10, pady=(10, 5))

        search_label = tk.Label(search_frame, text="Buscar servicio:",
                                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                font=('Segoe UI', 10))
        search_label.pack(side="left")

        search_entry = tk.Entry(search_frame, font=('Segoe UI', 10))
        search_entry.pack(side="left", fill="x", expand=True, padx=10)

        # Frame donde se mostrará el resultado
        result_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        result_frame.pack(fill="both", expand=True, padx=10, pady=10)

        def buscar_servicio(event=None):
            # Limpiar resultados anteriores
            for widget in result_frame.winfo_children():
                widget.destroy()

            nombre = search_entry.get().strip().lower()
            if not nombre:
                return

            servicios = self.obtener_servicios()
            encontrados = [s for s in servicios if nombre in s['nombre'].lower()]

            if encontrados:
                for servicio in encontrados:
                    self.crear_item_servicio(result_frame, servicio)
            else:
                no_result_label = tk.Label(result_frame, text="Servicio no encontrado",
                                        bg=self.colors['bg_card'], fg=self.colors['secondary'],
                                        font=('Segoe UI', 10, 'italic'))
                no_result_label.pack(pady=10)

        # Buscar al presionar Enter
        search_entry.bind("<Return>", buscar_servicio)

        # Opcional: botón de búsqueda
        btn_buscar = tk.Button(search_frame, text="Buscar",
                            bg=self.colors['primary'], fg=self.colors['text_light'],
                            font=('Segoe UI', 9, 'bold'), border=0,
                            padx=10, pady=5, cursor="hand2",
                            command=buscar_servicio)
        btn_buscar.pack(side="left", padx=5)

        
    def crear_item_servicio(self, parent, servicio):
        """Crea un item de servicio"""
        item_frame = tk.Frame(parent, bg=self.colors['bg_light'], 
                             relief="solid", bd=1)
        item_frame.pack(fill="x", padx=5, pady=3)
        
        info_frame = tk.Frame(item_frame, bg=self.colors['bg_light'])
        info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        
        name_label = tk.Label(info_frame, text=servicio['nombre'],
                             bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                             font=('Segoe UI', 10, 'bold'))
        name_label.pack(anchor="w")
        
        price_label = tk.Label(info_frame, text=f"₡{servicio['precio']:,}",
                              bg=self.colors['bg_light'], fg=self.colors['accent'],
                              font=('Segoe UI', 9))
        price_label.pack(anchor="w")
        
        duration_label = tk.Label(info_frame, text=f"Duración: {servicio['duracion_estimada']} min",
                                 bg=self.colors['bg_light'], fg=self.colors['secondary'],
                                 font=('Segoe UI', 8))
        duration_label.pack(anchor="w")
        
        btn_agregar = tk.Button(item_frame, text="Agregar",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 8, 'bold'), border=0,
                               padx=10, pady=5, cursor="hand2",
                               command=lambda s=servicio: self.agregar_servicio(s))
        btn_agregar.pack(side="right", padx=5, pady=5)
        
    def crear_panel_carrito(self, parent):
        """Crea el panel del carrito de compras"""
        title_label = tk.Label(parent, text="Carrito de Compras",
                              bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 14, 'bold'))
        title_label.pack(pady=(20, 15))
        
        # Cliente seleccionado
        cliente_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        cliente_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        cliente_label = tk.Label(cliente_frame, text="Cliente:",
                                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                font=('Segoe UI', 10, 'bold'))
        cliente_label.pack(side="left")
        
        self.cliente_info = tk.Label(cliente_frame, text="Sin seleccionar",
                                    bg=self.colors['bg_card'], fg=self.colors['secondary'],
                                    font=('Segoe UI', 10))
        self.cliente_info.pack(side="left", padx=(10, 0))
        
        # Lista de items en el carrito
        carrito_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        carrito_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        
        # Treeview para mostrar items
        columns = ('Tipo', 'Nombre', 'Cantidad', 'Precio Unit.', 'Subtotal')
        self.carrito_tree = ttk.Treeview(carrito_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.carrito_tree.heading(col, text=col)
            self.carrito_tree.column(col, width=80, anchor='center')
        
        self.carrito_tree.pack(fill="both", expand=True)
        
        # Frame de totales
        totales_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        totales_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Subtotal
        subtotal_frame = tk.Frame(totales_frame, bg=self.colors['bg_card'])
        subtotal_frame.pack(fill="x", pady=2)
        
        tk.Label(subtotal_frame, text="Subtotal:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(side="right", padx=(0, 10))
        
        self.subtotal_label = tk.Label(subtotal_frame, text="₡0",
                                      bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                      font=('Segoe UI', 10))
        self.subtotal_label.pack(side="right")
        
        # Impuesto
        impuesto_frame = tk.Frame(totales_frame, bg=self.colors['bg_card'])
        impuesto_frame.pack(fill="x", pady=2)
        
        tk.Label(impuesto_frame, text="IVA (13%):",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(side="right", padx=(0, 10))
        
        self.impuesto_label = tk.Label(impuesto_frame, text="₡0",
                                      bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                                      font=('Segoe UI', 10))
        self.impuesto_label.pack(side="right")
        
        # Total
        total_frame = tk.Frame(totales_frame, bg=self.colors['bg_card'])
        total_frame.pack(fill="x", pady=2)
        
        tk.Label(total_frame, text="TOTAL:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 12, 'bold')).pack(side="right", padx=(0, 10))
        
        self.total_label = tk.Label(total_frame, text="₡0",
                                   bg=self.colors['bg_card'], fg=self.colors['accent'],
                                   font=('Segoe UI', 12, 'bold'))
        self.total_label.pack(side="right")
        
        # Botones de acción
        botones_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        botones_frame.pack(fill="x", padx=20, pady=(15, 20))
        
        btn_limpiar = tk.Button(botones_frame, text="Limpiar Carrito",
                               bg=self.colors['danger'], fg=self.colors['text_light'],
                               font=('Segoe UI', 10, 'bold'), border=0,
                               padx=15, pady=8, cursor="hand2",
                               command=self.limpiar_carrito)
        btn_limpiar.pack(side="left", padx=(0, 10))
        
        btn_procesar = tk.Button(botones_frame, text="Procesar Venta",
                                bg=self.colors['success'], fg=self.colors['text_light'],
                                font=('Segoe UI', 10, 'bold'), border=0,
                                padx=15, pady=8, cursor="hand2",
                                command=self.procesar_venta)
        btn_procesar.pack(side="right")
        
    def obtener_productos(self):
        """Obtiene productos de la base de datos"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, codigo, nombre, precio_venta, stock, stock_minimo
                FROM productos 
                WHERE activo = 1 AND stock > 0
                ORDER BY nombre
            ''')
            
            productos = []
            for row in cursor.fetchall():
                productos.append({
                    'id': row[0],
                    'codigo': row[1],
                    'nombre': row[2],
                    'precio_venta': row[3],
                    'stock': row[4],
                    'stock_minimo': row[5]
                })
            
            return productos
        except Exception as e:
            print(f"Error obteniendo productos: {e}")
            return []
        finally:
            conn.close()
            
    def obtener_servicios(self):
        """Obtiene servicios de la base de datos"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, nombre, descripcion, precio, duracion_estimada
                FROM servicios 
                WHERE activo = 1
                ORDER BY nombre
            ''')
            
            servicios = []
            for row in cursor.fetchall():
                servicios.append({
                    'id': row[0],
                    'nombre': row[1],
                    'descripcion': row[2],
                    'precio': row[3],
                    'duracion_estimada': row[4]
                })
            
            return servicios
        except Exception as e:
            print(f"Error obteniendo servicios: {e}")
            return []
        finally:
            conn.close()
            
    def agregar_producto(self, producto):
        """Agrega un producto al carrito"""
        # Buscar si ya existe en el carrito
        for item in self.carrito_tree.get_children():
            values = self.carrito_tree.item(item)['values']
            if values[0] == 'Producto' and values[1] == producto['nombre']:
                # Incrementar cantidad
                nueva_cantidad = int(values[2]) + 1
                if nueva_cantidad <= producto['stock']:
                    nuevo_subtotal = nueva_cantidad * producto['precio_venta']
                    self.carrito_tree.item(item, values=(
                        'Producto', producto['nombre'], nueva_cantidad,
                        f"₡{producto['precio_venta']:,}", f"₡{nuevo_subtotal:,}"
                    ))
                    self.actualizar_totales()
                else:
                    messagebox.showwarning("Stock Insuficiente", 
                                         f"No hay suficiente stock para {producto['nombre']}")
                return
        
        # Agregar nuevo item
        subtotal = producto['precio_venta']
        self.carrito_tree.insert('', 'end', values=(
            'Producto', producto['nombre'], 1,
            f"₡{producto['precio_venta']:,}", f"₡{subtotal:,}"
        ))
        self.actualizar_totales()
        
    def agregar_servicio(self, servicio):
        """Agrega un servicio al carrito"""
        # Los servicios no se repiten, solo se agregan una vez
        for item in self.carrito_tree.get_children():
            values = self.carrito_tree.item(item)['values']
            if values[0] == 'Servicio' and values[1] == servicio['nombre']:
                messagebox.showinfo("Servicio Existente", 
                                   "Este servicio ya está en el carrito")
                return
        
        self.carrito_tree.insert('', 'end', values=(
            'Servicio', servicio['nombre'], 1,
            f"₡{servicio['precio']:,}", f"₡{servicio['precio']:,}"
        ))
        self.actualizar_totales()
        
    def actualizar_totales(self):
        """Actualiza los totales del carrito"""
        subtotal = 0
        for item in self.carrito_tree.get_children():
            values = self.carrito_tree.item(item)['values']
            # Extraer el valor numérico del subtotal
            subtotal_str = values[4].replace('₡', '').replace(',', '')
            subtotal += float(subtotal_str)
        
        impuesto = subtotal * 0.13
        total = subtotal + impuesto
        
        self.subtotal_label.config(text=f"₡{subtotal:,.2f}")
        self.impuesto_label.config(text=f"₡{impuesto:,.2f}")
        self.total_label.config(text=f"₡{total:,.2f}")
        
    def limpiar_carrito(self):
        """Limpia todos los items del carrito"""
        for item in self.carrito_tree.get_children():
            self.carrito_tree.delete(item)
        self.actualizar_totales()
        
    def buscar_cliente(self):
        """Abre ventana para buscar cliente"""
        self.ventana_buscar_cliente()
        
    def ventana_buscar_cliente(self):
        """Ventana para buscar y seleccionar cliente"""
        ventana = tk.Toplevel()
        ventana.title("Buscar Cliente")
        ventana.geometry("600x400")
        ventana.transient()
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (300)
        y = (ventana.winfo_screenheight() // 2) - (200)
        ventana.geometry(f"600x400+{x}+{y}")
        
        # Campo de búsqueda
        search_frame = tk.Frame(ventana, bg=self.colors['bg_light'])
        search_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Label(search_frame, text="Buscar por nombre o cédula:",
                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).pack(anchor="w")
        
        search_entry = tk.Entry(search_frame, font=('Segoe UI', 10), width=40)
        search_entry.pack(side="left", pady=(5, 0))
        
        btn_buscar = tk.Button(search_frame, text="Buscar",
                              bg=self.colors['accent'], fg=self.colors['text_light'],
                              font=('Segoe UI', 9, 'bold'), border=0,
                              padx=15, pady=5, cursor="hand2",
                              command=lambda: self.buscar_clientes_db(search_entry.get(), clientes_tree))
        btn_buscar.pack(side="left", padx=(10, 0), pady=(5, 0))
        
        # Lista de clientes
        clientes_frame = tk.Frame(ventana, bg=self.colors['bg_light'])
        clientes_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        columns = ('Nombre', 'Cédula', 'Teléfono', 'Email')
        clientes_tree = ttk.Treeview(clientes_frame, columns=columns, show='headings')
        
        for col in columns:
            clientes_tree.heading(col, text=col)
            clientes_tree.column(col, width=120)
        
        clientes_tree.pack(fill="both", expand=True)
        
        # Botones
        botones_frame = tk.Frame(ventana, bg=self.colors['bg_light'])
        botones_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        btn_seleccionar = tk.Button(botones_frame, text="Seleccionar Cliente",
                                   bg=self.colors['success'], fg=self.colors['text_light'],
                                   font=('Segoe UI', 10, 'bold'), border=0,
                                   padx=15, pady=8, cursor="hand2",
                                   command=lambda: self.seleccionar_cliente(clientes_tree, ventana))
        btn_seleccionar.pack(side="right", padx=(10, 0))
        
        btn_nuevo = tk.Button(botones_frame, text="Nuevo Cliente",
                             bg=self.colors['warning'], fg=self.colors['text_light'],
                             font=('Segoe UI', 10, 'bold'), border=0,
                             padx=15, pady=8, cursor="hand2",
                             command=lambda: self.nuevo_cliente_rapido(ventana))
        btn_nuevo.pack(side="right")
        
        # Cargar todos los clientes inicialmente
        self.cargar_todos_clientes(clientes_tree)
        
    def buscar_clientes_db(self, termino, tree):
        """Busca clientes en la base de datos"""
        # Limpiar tree
        for item in tree.get_children():
            tree.delete(item)
            
        if not termino.strip():
            self.cargar_todos_clientes(tree)
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT nombre, apellidos, cedula, telefono, email
                FROM clientes 
                WHERE nombre LIKE ? OR apellidos LIKE ? OR cedula LIKE ?
                ORDER BY nombre
            ''', (f'%{termino}%', f'%{termino}%', f'%{termino}%'))
            
            for row in cursor.fetchall():
                nombre_completo = f"{row[0]} {row[1]}"
                tree.insert('', 'end', values=(nombre_completo, row[2], row[3], row[4]))
        except Exception as e:
            print(f"Error buscando clientes: {e}")
        finally:
            conn.close()
            
    def cargar_todos_clientes(self, tree):
        """Carga todos los clientes en el tree"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT nombre, apellidos, cedula, telefono, email
                FROM clientes 
                ORDER BY nombre
            ''')
            
            for row in cursor.fetchall():
                nombre_completo = f"{row[0]} {row[1]}"
                tree.insert('', 'end', values=(nombre_completo, row[2], row[3], row[4]))
        except Exception as e:
            print(f"Error cargando clientes: {e}")
        finally:
            conn.close()
            
    def seleccionar_cliente(self, tree, ventana):
        """Selecciona un cliente del tree"""
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un cliente")
            return
            
        item = tree.item(selection[0])
        values = item['values']
        
        self.cliente_actual = {
            'nombre': values[0],
            'cedula': values[1],
            'telefono': values[2],
            'email': values[3]
        }
        
        self.cliente_info.config(text=f"{values[0]} - {values[1]}")
        ventana.destroy()
        
    def nuevo_cliente_rapido(self, parent_ventana):
        """Ventana para crear nuevo cliente rápidamente"""
        ventana = tk.Toplevel()
        ventana.title("Nuevo Cliente")
        ventana.geometry("400x300")
        ventana.transient(parent_ventana)
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (200)
        y = (ventana.winfo_screenheight() // 2) - (150)
        ventana.geometry(f"400x300+{x}+{y}")
        
        # Formulario
        form_frame = tk.Frame(ventana, bg=self.colors['bg_light'])
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        campos = [
            ("Nombre:", "nombre"),
            ("Apellidos:", "apellidos"),
            ("Cédula:", "cedula"),
            ("Teléfono:", "telefono"),
            ("Email:", "email")
        ]
        
        entries = {}
        
        for i, (label, key) in enumerate(campos):
            tk.Label(form_frame, text=label,
                    bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                    font=('Segoe UI', 10, 'bold')).grid(row=i, column=0, sticky="w", pady=5)
            
            entry = tk.Entry(form_frame, font=('Segoe UI', 10), width=25)
            entry.grid(row=i, column=1, sticky="ew", pady=5, padx=(10, 0))
            entries[key] = entry
            
        form_frame.grid_columnconfigure(1, weight=1)
        
        # Botones
        botones_frame = tk.Frame(ventana, bg=self.colors['bg_light'])
        botones_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        btn_guardar = tk.Button(botones_frame, text="Guardar",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 10, 'bold'), border=0,
                               padx=15, pady=8, cursor="hand2",
                               command=lambda: self.guardar_cliente_rapido(entries, ventana, parent_ventana))
        btn_guardar.pack(side="right")

    def guardar_cliente_rapido(self, entries, ventana, parent_ventana):
        """Guarda un nuevo cliente rápidamente"""
        datos = {key: entry.get().strip() for key, entry in entries.items()}

        if not all(datos.values()):
            messagebox.showwarning("Datos incompletos", "Debe completar todos los campos")
            return

        conn = self.db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO clientes (nombre, apellidos, cedula, telefono, email)
                VALUES (?, ?, ?, ?, ?)
            ''', (datos['nombre'], datos['apellidos'], datos['cedula'], datos['telefono'], datos['email']))

            conn.commit()
            messagebox.showinfo("Éxito", "Cliente registrado correctamente")
            ventana.destroy()
            parent_ventana.destroy()
            self.buscar_cliente()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el cliente: {e}")
        finally:
            conn.close()

    def nueva_venta(self):
        """Inicia una nueva venta"""
        self.limpiar_carrito()
        self.cliente_actual = None
        self.cliente_info.config(text="Sin seleccionar")

    def procesar_venta(self):
        """Procesa la venta actual"""
        if not self.cliente_actual:
            messagebox.showwarning("Cliente requerido", "Debe seleccionar un cliente")
            return

        items = self.carrito_tree.get_children()
        if not items:
            messagebox.showwarning("Carrito vacío", "Debe agregar al menos un producto o servicio")
            return

        # Calcular totales
        subtotal = 0
        for item in items:
            values = self.carrito_tree.item(item)['values']
            subtotal_str = values[4].replace('₡', '').replace(',', '')
            subtotal += float(subtotal_str)
        
        impuesto = subtotal * 0.13
        total = subtotal + impuesto

        conn = self.db.get_connection()
        cursor = conn.cursor()

        try:
            # Obtener cliente_id
            cursor.execute('SELECT id FROM clientes WHERE cedula = ?', (self.cliente_actual['cedula'],))
            cliente_result = cursor.fetchone()
            cliente_id = cliente_result[0] if cliente_result else None

            # Insertar venta principal
            cursor.execute('''
                INSERT INTO ventas (cliente_id, subtotal, impuesto, total, metodo_pago, vendedor)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (cliente_id, subtotal, impuesto, total, 'Efectivo', 'Vendedor'))

            venta_id = cursor.lastrowid

            # Insertar detalles de venta
            for item in items:
                tipo, nombre, cantidad, precio_str, subtotal_str = self.carrito_tree.item(item)['values']
                cantidad = int(cantidad)
                precio = float(precio_str.replace('₡', '').replace(',', ''))
                subtotal_item = float(subtotal_str.replace('₡', '').replace(',', ''))

                if tipo == 'Producto':
                    # Buscar producto_id
                    cursor.execute("SELECT id FROM productos WHERE nombre = ?", (nombre,))
                    producto_result = cursor.fetchone()
                    if producto_result:
                        producto_id = producto_result[0]
                        
                        # Insertar detalle de venta
                        cursor.execute('''
                            INSERT INTO detalle_ventas (venta_id, tipo, item_id, cantidad, precio_unitario, subtotal)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (venta_id, 'producto', producto_id, cantidad, precio, subtotal_item))

                        # Actualizar stock
                        cursor.execute("UPDATE productos SET stock = stock - ? WHERE id = ?", (cantidad, producto_id))
                        
                elif tipo == 'Servicio':
                    # Buscar servicio_id
                    cursor.execute("SELECT id FROM servicios WHERE nombre = ?", (nombre,))
                    servicio_result = cursor.fetchone()
                    if servicio_result:
                        servicio_id = servicio_result[0]
                        
                        # Insertar detalle de venta
                        cursor.execute('''
                            INSERT INTO detalle_ventas (venta_id, tipo, item_id, cantidad, precio_unitario, subtotal)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (venta_id, 'servicio', servicio_id, cantidad, precio, subtotal_item))

            conn.commit()
            messagebox.showinfo("Venta Exitosa", f"Venta procesada correctamente\nID: {venta_id}\nTotal: ₡{total:,.2f}")
            self.nueva_venta()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error al procesar", f"Ocurrió un error: {e}")
        finally:
            conn.close()

    def ver_historial_ventas(self):
        """Muestra el historial de ventas"""
        ventana = tk.Toplevel()
        ventana.title("Historial de Ventas")
        ventana.geometry("1000x600")
        ventana.transient()
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (500)
        y = (ventana.winfo_screenheight() // 2) - (300)
        ventana.geometry(f"1000x600+{x}+{y}")
        
        # Título
        title_label = tk.Label(ventana, text="HISTORIAL DE VENTAS",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=20)
        
        # Lista de ventas
        ventas_frame = tk.Frame(ventana, bg=self.colors['bg_light'])
        ventas_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        columns = ('ID', 'Fecha', 'Cliente', 'Total', 'Método Pago', 'Estado')
        ventas_tree = ttk.Treeview(ventas_frame, columns=columns, show='headings')
        
        for col in columns:
            ventas_tree.heading(col, text=col)
            ventas_tree.column(col, width=120)
        
        ventas_tree.pack(fill="both", expand=True)
        
        # Cargar ventas
        self.cargar_historial_ventas(ventas_tree)
        
        # Botón cerrar
        btn_cerrar = tk.Button(ventana, text="Cerrar",
                              bg=self.colors['secondary'], fg=self.colors['text_light'],
                              font=('Segoe UI', 10, 'bold'), border=0,
                              padx=20, pady=8, cursor="hand2",
                              command=ventana.destroy)
        btn_cerrar.pack(pady=20)
        
    def cargar_historial_ventas(self, tree):
        """Carga el historial de ventas"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT v.id, v.fecha_venta, c.nombre, c.apellidos, v.total, v.metodo_pago, v.estado
                FROM ventas v
                LEFT JOIN clientes c ON v.cliente_id = c.id
                ORDER BY v.fecha_venta DESC
                LIMIT 100
            ''')
            
            for row in cursor.fetchall():
                fecha = datetime.strptime(row[1], '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y %H:%M')
                cliente = f"{row[2]} {row[3]}" if row[2] and row[3] else "Cliente General"
                total = f"₡{row[4]:,.2f}"
                tree.insert('', 'end', values=(row[0], fecha, cliente, total, row[5], row[6]))
        except Exception as e:
            print(f"Error cargando historial de ventas: {e}")
        finally:
            conn.close()