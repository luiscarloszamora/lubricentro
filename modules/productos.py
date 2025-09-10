# modules/productos.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import re

class ProductosManager:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        self.productos_tree = None
        self.buscar_var = None
        self.filtro_categoria = None
        self.filtro_estado = None
            
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz completa de gestión de productos"""
        # Título principal
        title_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        title_frame.pack(fill="x", pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="GESTIÓN DE PRODUCTOS",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(side="left")
        
        # Botones de acción principales
        actions_frame = tk.Frame(title_frame, bg=self.colors['bg_light'])
        actions_frame.pack(side="right")
        
        btn_nuevo = tk.Button(actions_frame, text="➕ Nuevo Producto",
                             bg=self.colors['success'], fg=self.colors['text_light'],
                             font=('Segoe UI', 11, 'bold'), border=0,
                             padx=15, pady=8, cursor="hand2",
                             command=self.nuevo_producto)
        btn_nuevo.pack(side="left", padx=(0, 10))
        
        btn_importar = tk.Button(actions_frame, text="📁 Importar",
                                bg=self.colors['accent'], fg=self.colors['text_light'],
                                font=('Segoe UI', 11, 'bold'), border=0,
                                padx=15, pady=8, cursor="hand2",
                                command=self.importar_productos)
        btn_importar.pack(side="left", padx=(0, 10))
        
        btn_exportar = tk.Button(actions_frame, text="💾 Exportar",
                                bg=self.colors['warning'], fg=self.colors['text_light'],
                                font=('Segoe UI', 11, 'bold'), border=0,
                                padx=15, pady=8, cursor="hand2",
                                command=self.exportar_productos)
        btn_exportar.pack(side="left")
        
        # Panel de filtros y búsqueda
        self.crear_panel_filtros(parent)
        
        # Estadísticas rápidas
        self.mostrar_estadisticas(parent)
        
        # Tabla principal de productos
        self.crear_tabla_productos(parent)
        
        # Panel de acciones para productos seleccionados
        self.crear_panel_acciones(parent)
        
        # Cargar datos iniciales
        self.actualizar_tabla()
        self.actualizar_estadisticas()
        
    def crear_panel_filtros(self, parent):
        """Crea el panel de filtros y búsqueda"""
        filtros_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        filtros_frame.pack(fill="x", pady=(0, 20), padx=20)
        
        # Título del panel
        filter_title = tk.Label(filtros_frame, text="🔍 Filtros y Búsqueda",
                               bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                               font=('Segoe UI', 12, 'bold'))
        filter_title.pack(pady=(15, 10))
        
        # Frame para los controles
        controls_frame = tk.Frame(filtros_frame, bg=self.colors['bg_card'])
        controls_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Búsqueda por nombre/código
        tk.Label(controls_frame, text="Buscar:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, sticky="w", padx=(0, 5))
        
        self.buscar_var = tk.StringVar()
        self.buscar_var.trace('w', self.filtrar_productos)
        buscar_entry = tk.Entry(controls_frame, textvariable=self.buscar_var,
                               font=('Segoe UI', 10), width=25)
        buscar_entry.grid(row=0, column=1, padx=(0, 20), sticky="w")
        
        # Filtro por categoría
        tk.Label(controls_frame, text="Categoría:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, sticky="w", padx=(0, 5))
        
        self.filtro_categoria = ttk.Combobox(controls_frame, width=15, font=('Segoe UI', 10))
        self.filtro_categoria['values'] = self.obtener_categorias()
        self.filtro_categoria.bind('<<ComboboxSelected>>', self.filtrar_productos)
        self.filtro_categoria.grid(row=0, column=3, padx=(0, 20), sticky="w")
        
        # Filtro por estado
        tk.Label(controls_frame, text="Estado:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=0, column=4, sticky="w", padx=(0, 5))
        
        self.filtro_estado = ttk.Combobox(controls_frame, width=12, font=('Segoe UI', 10))
        self.filtro_estado['values'] = ['Todos', 'Activos', 'Inactivos', 'Bajo Stock', 'Sin Stock']
        self.filtro_estado.set('Todos')
        self.filtro_estado.bind('<<ComboboxSelected>>', self.filtrar_productos)
        self.filtro_estado.grid(row=0, column=5, padx=(0, 20), sticky="w")
        
        # Botón limpiar filtros
        btn_limpiar = tk.Button(controls_frame, text="🗑️ Limpiar",
                               bg=self.colors['secondary'], fg=self.colors['text_light'],
                               font=('Segoe UI', 9, 'bold'), border=0,
                               padx=10, pady=5, cursor="hand2",
                               command=self.limpiar_filtros)
        btn_limpiar.grid(row=0, column=6, sticky="w")
        
    def mostrar_estadisticas(self, parent):
        """Muestra estadísticas rápidas de productos"""
        stats_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        stats_frame.pack(fill="x", pady=(0, 20))
        
        stats = self.obtener_estadisticas_productos()
        
        estadisticas = [
            ("Total Productos", stats['total'], self.colors['primary']),
            ("Productos Activos", stats['activos'], self.colors['success']),
            ("Bajo Stock", stats['bajo_stock'], self.colors['warning']),
            ("Sin Stock", stats['sin_stock'], self.colors['danger'])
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
            
    def crear_tabla_productos(self, parent):
        """Crea la tabla principal de productos"""
        tabla_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        tabla_frame.pack(fill="both", expand=True, pady=(0, 20), padx=20)
        
        # Título de la tabla
        tabla_title = tk.Label(tabla_frame, text="📦 Lista de Productos",
                              bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 14, 'bold'))
        tabla_title.pack(pady=(15, 10))
        
        # Frame para la tabla y scrollbars
        tree_frame = tk.Frame(tabla_frame, bg=self.colors['bg_card'])
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Definir columnas
        columns = ("ID", "Código", "Nombre", "Categoría", "Precio Compra", 
                  "Precio Venta", "Stock", "Stock Min", "Proveedor", "Estado")
        
        self.productos_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        # Configurar columnas
        column_configs = {
            "ID": {"width": 50, "anchor": "center"},
            "Código": {"width": 100, "anchor": "center"},
            "Nombre": {"width": 200, "anchor": "w"},
            "Categoría": {"width": 120, "anchor": "center"},
            "Precio Compra": {"width": 100, "anchor": "e"},
            "Precio Venta": {"width": 100, "anchor": "e"},
            "Stock": {"width": 80, "anchor": "center"},
            "Stock Min": {"width": 80, "anchor": "center"},
            "Proveedor": {"width": 120, "anchor": "w"},
            "Estado": {"width": 80, "anchor": "center"}
        }
        
        for col in columns:
            self.productos_tree.heading(col, text=col, command=lambda c=col: self.ordenar_por_columna(c))
            config = column_configs.get(col, {"width": 100, "anchor": "center"})
            self.productos_tree.column(col, width=config["width"], anchor=config["anchor"])
        
        # Scrollbars
        scrollbar_v = ttk.Scrollbar(tree_frame, orient="vertical", command=self.productos_tree.yview)
        scrollbar_h = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.productos_tree.xview)
        
        self.productos_tree.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)
        
        # Posicionar elementos
        self.productos_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_v.grid(row=0, column=1, sticky="ns")
        scrollbar_h.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Eventos
        self.productos_tree.bind('<Double-1>', self.editar_producto)
        self.productos_tree.bind('<Button-3>', self.mostrar_menu_contextual)
        
    def crear_panel_acciones(self, parent):
        """Crea el panel de acciones para productos seleccionados"""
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
            ("✏️ Editar", self.colors['warning'], self.editar_producto_seleccionado),
            ("📋 Duplicar", self.colors['accent'], self.duplicar_producto),
            ("📊 Historial", self.colors['primary'], self.ver_historial_producto),
            ("🏷️ Etiquetas", self.colors['secondary'], self.imprimir_etiquetas),
            ("❌ Eliminar", self.colors['danger'], self.eliminar_producto),
            ("⚙️ Ajustar Stock", self.colors['success'], self.ajustar_stock)
        ]
        
        for i, (texto, color, comando) in enumerate(botones):
            btn = tk.Button(botones_frame, text=texto,
                           bg=color, fg=self.colors['text_light'],
                           font=('Segoe UI', 10, 'bold'), border=0,
                           padx=15, pady=8, cursor="hand2",
                           command=comando)
            btn.grid(row=0, column=i, padx=5)
            
    def obtener_categorias(self):
        """Obtiene las categorías disponibles"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT DISTINCT categoria FROM productos WHERE categoria IS NOT NULL ORDER BY categoria')
            categorias = ['Todas'] + [row[0] for row in cursor.fetchall()]
            return categorias
        except Exception as e:
            print(f"Error obteniendo categorías: {e}")
            return ['Todas']
        finally:
            conn.close()
            
    def obtener_estadisticas_productos(self):
        """Obtiene estadísticas de productos"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Total de productos
            cursor.execute('SELECT COUNT(*) FROM productos WHERE activo = 1')
            total = cursor.fetchone()[0] or 0
            
            # Productos activos (con stock > 0)
            cursor.execute('SELECT COUNT(*) FROM productos WHERE stock > 0 AND activo = 1')
            activos = cursor.fetchone()[0] or 0
            
            # Productos bajo stock
            cursor.execute('''
                SELECT COUNT(*) FROM productos 
                WHERE stock > 0 AND stock <= stock_minimo AND activo = 1
            ''')
            bajo_stock = cursor.fetchone()[0] or 0
            
            # Productos sin stock
            cursor.execute('SELECT COUNT(*) FROM productos WHERE stock = 0 AND activo = 1')
            sin_stock = cursor.fetchone()[0] or 0
            
            return {
                'total': total,
                'activos': activos,
                'bajo_stock': bajo_stock,
                'sin_stock': sin_stock
            }
        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {'total': 0, 'activos': 0, 'bajo_stock': 0, 'sin_stock': 0}
        finally:
            conn.close()

    def obtener_productos(self, filtros=None):
        """Obtiene productos con filtros opcionales"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
    
        try:
            query = '''
                SELECT p.id, p.codigo, p.nombre, 
                    COALESCE(p.categoria, 'Sin categoría') as categoria, 
                    COALESCE(p.precio_compra, 0) as precio_compra,
                    COALESCE(p.precio_venta, 0) as precio_venta,
                    COALESCE(p.precio, p.precio_venta, 0) as precio,
                    COALESCE(p.stock, 0) as stock, 
                    COALESCE(p.stock_minimo, 0) as stock_minimo, 
                    COALESCE(p.proveedor, 'Sin proveedor') as proveedor, 
                    COALESCE(p.activo, 1) as activo
                FROM productos p
                WHERE 1=1
            '''
            params = []
        
            if filtros:
                if filtros.get('busqueda'):
                    query += ' AND (p.nombre LIKE ? OR p.codigo LIKE ? OR p.descripcion LIKE ?)'
                    busqueda = f"%{filtros['busqueda']}%"
                    params.extend([busqueda, busqueda, busqueda])
                    
                if filtros.get('categoria') and filtros['categoria'] != 'Todas':
                    query += ' AND p.categoria = ?'
                    params.append(filtros['categoria'])
                    
                if filtros.get('estado'):
                    if filtros['estado'] == 'Activos':
                        query += ' AND p.activo = 1'
                    elif filtros['estado'] == 'Inactivos':
                        query += ' AND p.activo = 0'
                    elif filtros['estado'] == 'Bajo Stock':
                        query += ' AND p.stock <= p.stock_minimo AND p.activo = 1'
                    elif filtros['estado'] == 'Sin Stock':
                        query += ' AND p.stock = 0 AND p.activo = 1'
        
            query += ' ORDER BY p.nombre'
        
            cursor.execute(query, params)
            return cursor.fetchall()
        
        except Exception as e:
            print(f"Error obteniendo productos: {e}")
            return []
        finally:
            conn.close()
            
    def actualizar_tabla(self):
        """Actualiza la tabla de productos"""
        if not self.productos_tree:
            return
            
        # Limpiar tabla
        for item in self.productos_tree.get_children():
            self.productos_tree.delete(item)
            
        # Obtener filtros actuales
        filtros = {}
        if self.buscar_var and self.buscar_var.get():
            filtros['busqueda'] = self.buscar_var.get()
        if self.filtro_categoria and self.filtro_categoria.get():
            filtros['categoria'] = self.filtro_categoria.get()
        if self.filtro_estado and self.filtro_estado.get():
            filtros['estado'] = self.filtro_estado.get()
            
        # Obtener productos
        productos = self.obtener_productos(filtros)
        
        # Insertar productos en la tabla
        # Insertar productos en la tabla
        for producto in productos:
            try:
                # Formatear valores con manejo de errores
                precio_compra = f"₡{float(producto[4] or 0):,.2f}"
                precio_venta = f"₡{float(producto[5] or 0):,.2f}"
                stock = int(producto[7] or 0)
                stock_min = int(producto[8] or 0)
                estado = "Activo" if producto[10] else "Inactivo"
                
                # Insertar en tabla
                item_id = self.productos_tree.insert("", "end", values=(
                    producto[0],    # ID
                    producto[1],    # Código
                    producto[2],    # Nombre
                    producto[3],    # Categoría
                    precio_compra,  # Precio Compra
                    precio_venta,   # Precio Venta
                    stock,          # Stock
                    stock_min,      # Stock Mínimo
                    producto[9],    # Proveedor
                    estado          # Estado
                ))
                
                # Colorear filas según estado del stock
                if stock == 0:  # Sin stock
                    self.productos_tree.set(item_id, 'Stock', f"{stock} ⚠️")
                elif stock <= stock_min:  # Bajo stock
                    self.productos_tree.set(item_id, 'Stock', f"{stock} ⚡")
            
            except Exception as e:
                print(f"Error procesando producto {producto[0]}: {e}")
                continue
                
    def actualizar_estadisticas(self):
        """Actualiza las estadísticas mostradas"""
        # Este método sería llamado después de actualizar la tabla
        pass
        
    def filtrar_productos(self, *args):
        """Filtra productos según los criterios seleccionados"""
        self.actualizar_tabla()
        
    def limpiar_filtros(self):
        """Limpia todos los filtros"""
        if self.buscar_var:
            self.buscar_var.set('')
        if self.filtro_categoria:
            self.filtro_categoria.set('Todas')
        if self.filtro_estado:
            self.filtro_estado.set('Todos')
        self.actualizar_tabla()
        
    def ordenar_por_columna(self, columna):
        """Ordena la tabla por la columna especificada"""
        # Implementar ordenamiento
        messagebox.showinfo("Función en Desarrollo", f"Ordenar por {columna} - En desarrollo")
        
    def nuevo_producto(self):
        """Abre el formulario para crear un nuevo producto"""
        self.abrir_formulario_producto()
        
    def editar_producto(self, event=None):
        """Edita el producto seleccionado (doble clic)"""
        selection = self.productos_tree.selection()
        if selection:
            item = self.productos_tree.item(selection[0])
            producto_id = item['values'][0]
            self.abrir_formulario_producto(producto_id)
            
    def editar_producto_seleccionado(self):
        """Edita el producto seleccionado (botón)"""
        selection = self.productos_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un producto para editar")
            return
        self.editar_producto()
        
    def abrir_formulario_producto(self, producto_id=None):
        """Abre el formulario de producto para crear/editar"""
        ventana = tk.Toplevel()
        ventana.title("Nuevo Producto" if not producto_id else "Editar Producto")
        ventana.geometry("800x700")
        ventana.transient()
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 400
        y = (ventana.winfo_screenheight() // 2) - 350
        ventana.geometry(f"800x700+{x}+{y}")
        
        FormularioProducto(ventana, self.db, self.colors, producto_id, self.actualizar_tabla)
        
    def duplicar_producto(self):
        """Duplica el producto seleccionado"""
        selection = self.productos_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un producto para duplicar")
            return
            
        respuesta = messagebox.askyesno("Confirmar", "¿Desea duplicar el producto seleccionado?")
        if respuesta:
            # Implementar duplicación
            messagebox.showinfo("Función en Desarrollo", "Duplicación de productos - En desarrollo")
            
    def ver_historial_producto(self):
        """Muestra el historial del producto seleccionado"""
        selection = self.productos_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un producto")
            return
            
        # Implementar historial
        messagebox.showinfo("Función en Desarrollo", "Historial de productos - En desarrollo")
        
    def imprimir_etiquetas(self):
        """Imprime etiquetas del producto seleccionado"""
        selection = self.productos_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un producto")
            return
            
        # Implementar impresión de etiquetas
        messagebox.showinfo("Función en Desarrollo", "Impresión de etiquetas - En desarrollo")
        
    def eliminar_producto(self):
        """Elimina el producto seleccionado"""
        selection = self.productos_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un producto para eliminar")
            return
            
        item = self.productos_tree.item(selection[0])
        producto_nombre = item['values'][2]
        
        respuesta = messagebox.askyesno("Confirmar Eliminación", 
                                       f"¿Está seguro que desea eliminar el producto:\n'{producto_nombre}'?\n\n"
                                       "Esta acción no se puede deshacer.")
        if respuesta:
            producto_id = item['values'][0]
            if self.eliminar_producto_bd(producto_id):
                messagebox.showinfo("Éxito", "Producto eliminado correctamente")
                self.actualizar_tabla()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el producto")
                
    def eliminar_producto_bd(self, producto_id):
        """Elimina un producto de la base de datos"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE productos SET activo = 0 WHERE id = ?', (producto_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error eliminando producto: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
            
    def ajustar_stock(self):
        """Ajusta el stock del producto seleccionado"""
        selection = self.productos_tree.selection()
        if not selection:
            messagebox.showwarning("Selección Requerida", "Debe seleccionar un producto")
            return
            
        item = self.productos_tree.item(selection[0])
        producto_id = item['values'][0]
        producto_nombre = item['values'][2]
        stock_actual = item['values'][6]
        
        # Ventana para ajustar stock
        self.abrir_ventana_ajuste_stock(producto_id, producto_nombre, stock_actual)
        
    def abrir_ventana_ajuste_stock(self, producto_id, nombre, stock_actual):
        """Abre ventana para ajustar stock"""
        ventana = tk.Toplevel()
        ventana.title(f"Ajustar Stock - {nombre}")
        ventana.geometry("400x300")
        ventana.transient()
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 200
        y = (ventana.winfo_screenheight() // 2) - 150
        ventana.geometry(f"400x300+{x}+{y}")
        
        AjusteStock(ventana, self.db, self.colors, producto_id, nombre, stock_actual, self.actualizar_tabla)
        
    def mostrar_menu_contextual(self, event):
        """Muestra menú contextual al hacer clic derecho"""
        # Seleccionar el item donde se hizo clic
        item = self.productos_tree.identify_row(event.y)
        if item:
            self.productos_tree.selection_set(item)
            
            # Crear menú contextual
            menu = tk.Menu(self.productos_tree, tearoff=0)
            menu.add_command(label="✏️ Editar", command=self.editar_producto_seleccionado)
            menu.add_command(label="📋 Duplicar", command=self.duplicar_producto)
            menu.add_separator()
            menu.add_command(label="⚙️ Ajustar Stock", command=self.ajustar_stock)
            menu.add_command(label="📊 Ver Historial", command=self.ver_historial_producto)
            menu.add_separator()
            menu.add_command(label="❌ Eliminar", command=self.eliminar_producto)
            
            menu.post(event.x_root, event.y_root)
            
    def importar_productos(self):
        """Importa productos desde archivo CSV/Excel"""
        messagebox.showinfo("Función en Desarrollo", "Importación de productos - En desarrollo")
        
    def exportar_productos(self):
        """Exporta productos a archivo CSV/Excel"""
        messagebox.showinfo("Función en Desarrollo", "Exportación de productos - En desarrollo")


class FormularioProducto:
    """Formulario para crear/editar productos"""
    def __init__(self, ventana, db, colors, producto_id=None, callback_actualizar=None):
        self.ventana = ventana
        self.db = db
        self.colors = colors
        self.producto_id = producto_id
        self.callback_actualizar = callback_actualizar
        
        self.crear_interfaz()
        
        if producto_id:
            self.cargar_datos_producto()
            
    def crear_interfaz(self):
        """Crea la interfaz del formulario"""
        # Título
        titulo = "Editar Producto" if self.producto_id else "Nuevo Producto"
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
        self.codigo_var = tk.StringVar()
        self.nombre_var = tk.StringVar()
        self.descripcion_var = tk.StringVar()
        self.categoria_var = tk.StringVar()
        self.marca_var = tk.StringVar()
        self.modelo_var = tk.StringVar()
        self.precio_compra_var = tk.StringVar()
        self.precio_venta_var = tk.StringVar()
        self.stock_var = tk.StringVar()
        self.stock_min_var = tk.StringVar()
        self.stock_max_var = tk.StringVar()
        self.proveedor_var = tk.StringVar()
        self.ubicacion_var = tk.StringVar()
        self.activo_var = tk.BooleanVar(value=True)
        
        # Lista de campos del formulario
        campos = [
            ("Código del Producto *", self.codigo_var, "entry"),
            ("Nombre del Producto *", self.nombre_var, "entry"),
            ("Descripción", self.descripcion_var, "text"),
            ("Categoría *", self.categoria_var, "combo"),
            ("Marca", self.marca_var, "entry"),
            ("Modelo", self.modelo_var, "entry"),
            ("Precio de Compra *", self.precio_compra_var, "money"),
            ("Precio de Venta *", self.precio_venta_var, "money"),
            ("Stock Actual *", self.stock_var, "number"),
            ("Stock Mínimo *", self.stock_min_var, "number"),
            ("Stock Máximo", self.stock_max_var, "number"),
            ("Proveedor", self.proveedor_var, "combo"),
            ("Ubicación en Almacén", self.ubicacion_var, "entry"),
            ("Producto Activo", self.activo_var, "checkbox")
        ]
        
        self.widgets_campos = {}
        
        for i, (label_text, variable, tipo) in enumerate(campos):
            # Label
            label = tk.Label(campos_frame, text=label_text,
                           bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                           font=('Segoe UI', 10, 'bold'), anchor="w")
            label.grid(row=i, column=0, sticky="w", pady=(5, 2), padx=(0, 10))
            
            # Widget según tipo
            if tipo == "entry":
                widget = tk.Entry(campos_frame, textvariable=variable,
                                font=('Segoe UI', 10), width=40)
            elif tipo == "text":
                widget = tk.Text(campos_frame, height=3, width=40,
                               font=('Segoe UI', 10))
            elif tipo == "combo":
                widget = ttk.Combobox(campos_frame, textvariable=variable,
                                    font=('Segoe UI', 10), width=37)
                if "Categoría" in label_text:
                    widget['values'] = self.obtener_categorias()
                elif "Proveedor" in label_text:
                    widget['values'] = self.obtener_proveedores()
            elif tipo == "money":
                widget = tk.Entry(campos_frame, textvariable=variable,
                                font=('Segoe UI', 10), width=40)
                # Agregar validación para números
                widget.bind('<KeyRelease>', self.validar_numero)
            elif tipo == "number":
                widget = tk.Entry(campos_frame, textvariable=variable,
                                font=('Segoe UI', 10), width=40)
                widget.bind('<KeyRelease>', self.validar_entero)
            elif tipo == "checkbox":
                widget = tk.Checkbutton(campos_frame, variable=variable,
                                      bg=self.colors['bg_card'], font=('Segoe UI', 10))
            
            widget.grid(row=i, column=1, sticky="w", pady=(5, 2))
            self.widgets_campos[label_text] = widget
            
        campos_frame.grid_columnconfigure(1, weight=1)
        
    def crear_botones_accion(self, parent):
        """Crea los botones de acción"""
        botones_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        botones_frame.pack(pady=30)
        
        # Botón Guardar
        btn_guardar = tk.Button(botones_frame, text="💾 Guardar Producto",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 12, 'bold'), border=0,
                               padx=25, pady=12, cursor="hand2",
                               command=self.guardar_producto)
        btn_guardar.pack(side="left", padx=(0, 15))
        
        # Botón Limpiar (solo para nuevo producto)
        if not self.producto_id:
            btn_limpiar = tk.Button(botones_frame, text="🗑️ Limpiar Campos",
                                   bg=self.colors['warning'], fg=self.colors['text_light'],
                                   font=('Segoe UI', 12, 'bold'), border=0,
                                   padx=25, pady=12, cursor="hand2",
                                   command=self.limpiar_campos)
            btn_limpiar.pack(side="left", padx=(0, 15))
        
        # Botón Cancelar
        btn_cancelar = tk.Button(botones_frame, text="❌ Cancelar",
                                bg=self.colors['danger'], fg=self.colors['text_light'],
                                font=('Segoe UI', 12, 'bold'), border=0,
                                padx=25, pady=12, cursor="hand2",
                                command=self.ventana.destroy)
        btn_cancelar.pack(side="left")
        
    def obtener_categorias(self):
        """Obtiene las categorías disponibles"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT DISTINCT categoria FROM productos WHERE categoria IS NOT NULL ORDER BY categoria')
            categorias = [row[0] for row in cursor.fetchall()]
            
            # Agregar categorías predeterminadas si no existen
            categorias_default = ['Aceites', 'Filtros', 'Neumáticos', 'Frenos', 'Suspensión', 
                                 'Electricidad', 'Carrocería', 'Motor', 'Transmisión', 'Herramientas']
            
            for cat in categorias_default:
                if cat not in categorias:
                    categorias.append(cat)
                    
            return sorted(categorias)
        except Exception as e:
            print(f"Error obteniendo categorías: {e}")
            return ['Aceites', 'Filtros', 'Neumáticos', 'Frenos', 'Suspensión']
        finally:
            conn.close()
            
    def obtener_proveedores(self):
        """Obtiene los proveedores disponibles"""
        # En un sistema real, esto vendría de una tabla de proveedores
        return ['Proveedor A', 'Proveedor B', 'Proveedor C', 'Mobil', 'Shell', 'Castrol']
        
    def validar_numero(self, event):
        """Valida que el campo contenga solo números decimales"""
        valor = event.widget.get()
        if valor:
            try:
                float(valor.replace(',', ''))
            except ValueError:
                # Remover caracteres no válidos
                nuevo_valor = re.sub(r'[^\d.,]', '', valor)
                event.widget.delete(0, tk.END)
                event.widget.insert(0, nuevo_valor)
                
    def validar_entero(self, event):
        """Valida que el campo contenga solo números enteros"""
        valor = event.widget.get()
        if valor:
            try:
                int(valor)
            except ValueError:
                # Remover caracteres no válidos
                nuevo_valor = re.sub(r'[^\d]', '', valor)
                event.widget.delete(0, tk.END)
                event.widget.insert(0, nuevo_valor)
                
    def cargar_datos_producto(self):
        """Carga los datos del producto para edición"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT codigo, nombre, descripcion, categoria, marca, modelo,
                       precio_compra, precio_venta, stock, stock_minimo, stock_maximo,
                       proveedor, ubicacion, activo
                FROM productos WHERE id = ?
            ''', (self.producto_id,))
            
            producto = cursor.fetchone()
            if producto:
                self.codigo_var.set(producto[0] or '')
                self.nombre_var.set(producto[1] or '')
                
                # Para el campo de texto (descripción)
                desc_widget = self.widgets_campos.get("Descripción")
                if desc_widget and producto[2]:
                    desc_widget.delete(1.0, tk.END)
                    desc_widget.insert(1.0, producto[2])
                
                self.categoria_var.set(producto[3] or '')
                self.marca_var.set(producto[4] or '')
                self.modelo_var.set(producto[5] or '')
                self.precio_compra_var.set(str(producto[6]) if producto[6] else '')
                self.precio_venta_var.set(str(producto[7]) if producto[7] else '')
                self.stock_var.set(str(producto[8]) if producto[8] else '')
                self.stock_min_var.set(str(producto[9]) if producto[9] else '')
                self.stock_max_var.set(str(producto[10]) if producto[10] else '')
                self.proveedor_var.set(producto[11] or '')
                self.ubicacion_var.set(producto[12] or '')
                self.activo_var.set(bool(producto[13]))
                
        except Exception as e:
            print(f"Error cargando producto: {e}")
            messagebox.showerror("Error", "No se pudo cargar la información del producto")
        finally:
            conn.close()
            
    def limpiar_campos(self):
        """Limpia todos los campos del formulario"""
        self.codigo_var.set('')
        self.nombre_var.set('')
        self.categoria_var.set('')
        self.marca_var.set('')
        self.modelo_var.set('')
        self.precio_compra_var.set('')
        self.precio_venta_var.set('')
        self.stock_var.set('')
        self.stock_min_var.set('')
        self.stock_max_var.set('')
        self.proveedor_var.set('')
        self.ubicacion_var.set('')
        self.activo_var.set(True)
        
        # Limpiar campo de texto
        desc_widget = self.widgets_campos.get("Descripción")
        if desc_widget:
            desc_widget.delete(1.0, tk.END)
            
    def validar_campos(self):
        """Valida los campos obligatorios"""
        errores = []
        
        if not self.codigo_var.get().strip():
            errores.append("Código del producto es obligatorio")
        if not self.nombre_var.get().strip():
            errores.append("Nombre del producto es obligatorio")
        if not self.categoria_var.get().strip():
            errores.append("Categoría es obligatoria")
        if not self.precio_compra_var.get().strip():
            errores.append("Precio de compra es obligatorio")
        if not self.precio_venta_var.get().strip():
            errores.append("Precio de venta es obligatorio")
        if not self.stock_var.get().strip():
            errores.append("Stock actual es obligatorio")
        if not self.stock_min_var.get().strip():
            errores.append("Stock mínimo es obligatorio")
            
        # Validar que los precios sean números válidos
        try:
            precio_compra = float(self.precio_compra_var.get().replace(',', ''))
            precio_venta = float(self.precio_venta_var.get().replace(',', ''))
            
            if precio_compra < 0:
                errores.append("El precio de compra no puede ser negativo")
            if precio_venta < 0:
                errores.append("El precio de venta no puede ser negativo")
            if precio_venta < precio_compra:
                respuesta = messagebox.askyesno("Advertencia", 
                    "El precio de venta es menor que el precio de compra. ¿Desea continuar?")
                if not respuesta:
                    errores.append("Precio de venta debe ser mayor o igual al precio de compra")
                    
        except ValueError:
            errores.append("Los precios deben ser números válidos")
            
        # Validar stocks
        try:
            stock = int(self.stock_var.get())
            stock_min = int(self.stock_min_var.get())
            
            if stock < 0:
                errores.append("El stock no puede ser negativo")
            if stock_min < 0:
                errores.append("El stock mínimo no puede ser negativo")
                
            if self.stock_max_var.get().strip():
                stock_max = int(self.stock_max_var.get())
                if stock_max < stock_min:
                    errores.append("El stock máximo debe ser mayor al stock mínimo")
                    
        except ValueError:
            errores.append("Los valores de stock deben ser números enteros")
            
        return errores
        
    def guardar_producto(self):
        """Guarda el producto en la base de datos"""
        # Validar campos
        errores = self.validar_campos()
        if errores:
            messagebox.showerror("Errores de Validación", "\n".join(errores))
            return
            
        # Verificar código duplicado (solo para productos nuevos o diferentes)
        if self.codigo_duplicado():
            messagebox.showerror("Error", "Ya existe un producto con este código")
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Obtener descripción del widget de texto
            desc_widget = self.widgets_campos.get("Descripción")
            descripcion = desc_widget.get(1.0, tk.END).strip() if desc_widget else ''
            
            # Preparar datos
            datos = (
                self.codigo_var.get().strip(),
                self.nombre_var.get().strip(),
                descripcion,
                self.categoria_var.get().strip(),
                self.marca_var.get().strip() or None,
                self.modelo_var.get().strip() or None,
                float(self.precio_compra_var.get().replace(',', '')),
                float(self.precio_venta_var.get().replace(',', '')),
                int(self.stock_var.get()),
                int(self.stock_min_var.get()),
                int(self.stock_max_var.get()) if self.stock_max_var.get().strip() else None,
                self.proveedor_var.get().strip() or None,
                self.ubicacion_var.get().strip() or None,
                1 if self.activo_var.get() else 0,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )
            
            if self.producto_id:
                if self.producto_id:
                    precio_venta = float(self.precio_venta_var.get().replace(',', ''))
                cursor.execute('''
                    UPDATE productos SET
                        codigo = ?, nombre = ?, descripcion = ?, categoria = ?,
                        marca = ?, modelo = ?, precio_compra = ?, precio_venta = ?, precio = ?,
                        stock = ?, stock_minimo = ?, stock_maximo = ?,
                        proveedor = ?, ubicacion = ?, activo = ?
                    WHERE id = ?
                ''', datos[:8] + (precio_venta,) + datos[8:14] + (self.producto_id,))
                mensaje = "Producto actualizado correctamente"
            else:
                precio_venta = float(self.precio_venta_var.get().replace(',', ''))
                cursor.execute('''
                    INSERT INTO productos (
                        codigo, nombre, descripcion, categoria, marca, modelo,
                        precio_compra, precio_venta, precio, stock, stock_minimo, stock_maximo,
                        proveedor, ubicacion, activo
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', datos[:8] + (precio_venta,) + datos[8:14])
                mensaje = "Producto creado correctamente"
                
            conn.commit()
            messagebox.showinfo("Éxito", mensaje)
            
            # Actualizar tabla si hay callback
            if self.callback_actualizar:
                self.callback_actualizar()
                
            # Cerrar ventana
            self.ventana.destroy()
            
        except Exception as e:
            conn.rollback()
            print(f"Error guardando producto: {e}")
            messagebox.showerror("Error", f"No se pudo guardar el producto: {str(e)}")
        finally:
            conn.close()
            
    def codigo_duplicado(self):
        """Verifica si el código ya existe"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.producto_id:
                cursor.execute('SELECT id FROM productos WHERE codigo = ? AND id != ?', 
                             (self.codigo_var.get().strip(), self.producto_id))
            else:
                cursor.execute('SELECT id FROM productos WHERE codigo = ?', 
                             (self.codigo_var.get().strip(),))
                
            return cursor.fetchone() is not None
        except Exception as e:
            print(f"Error verificando código: {e}")
            return False
        finally:
            conn.close()
    
    def actualizar_precio_bd(self, producto_id, precio_venta):
        """Actualiza la columna precio para mantener sincronización"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE productos SET precio = ? WHERE id = ?', (precio_venta, producto_id))
            conn.commit()
        except Exception as e:
            print(f"Error actualizando precio: {e}")
        finally:
            conn.close()

class AjusteStock:
    """Ventana para ajustar stock de productos"""
    def __init__(self, ventana, db, colors, producto_id, nombre, stock_actual, callback_actualizar):
        self.ventana = ventana
        self.db = db
        self.colors = colors
        self.producto_id = producto_id
        self.nombre = nombre
        self.stock_actual = int(stock_actual)
        self.callback_actualizar = callback_actualizar
        
        self.crear_interfaz()
        
    def crear_interfaz(self):
        """Crea la interfaz de ajuste de stock"""
        # Título
        title_label = tk.Label(self.ventana, text=f"Ajustar Stock",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(20, 10))
        
        # Información del producto
        info_frame = tk.Frame(self.ventana, bg=self.colors['bg_card'], relief="solid", bd=1)
        info_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        tk.Label(info_frame, text=f"Producto: {self.nombre}",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 12, 'bold')).pack(pady=(15, 5))
        
        tk.Label(info_frame, text=f"Stock Actual: {self.stock_actual} unidades",
                bg=self.colors['bg_card'], fg=self.colors['accent'],
                font=('Segoe UI', 11)).pack(pady=(0, 15))
        
        # Opciones de ajuste
        ajuste_frame = tk.Frame(self.ventana, bg=self.colors['bg_card'], relief="solid", bd=1)
        ajuste_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        tk.Label(ajuste_frame, text="Tipo de Ajuste:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 12, 'bold')).pack(pady=(15, 10))
        
        self.tipo_ajuste = tk.StringVar(value="entrada")
        
        tk.Radiobutton(ajuste_frame, text="➕ Entrada de Stock (Agregar)",
                      variable=self.tipo_ajuste, value="entrada",
                      bg=self.colors['bg_card'], font=('Segoe UI', 10)).pack(anchor="w", padx=30)
        
        tk.Radiobutton(ajuste_frame, text="➖ Salida de Stock (Quitar)",
                      variable=self.tipo_ajuste, value="salida",
                      bg=self.colors['bg_card'], font=('Segoe UI', 10)).pack(anchor="w", padx=30)
        
        tk.Radiobutton(ajuste_frame, text="🔄 Ajuste Manual (Establecer cantidad exacta)",
                      variable=self.tipo_ajuste, value="manual",
                      bg=self.colors['bg_card'], font=('Segoe UI', 10)).pack(anchor="w", padx=30, pady=(0, 15))
        
        # Cantidad
        cantidad_frame = tk.Frame(ajuste_frame, bg=self.colors['bg_card'])
        cantidad_frame.pack(fill="x", padx=30, pady=(0, 15))
        
        tk.Label(cantidad_frame, text="Cantidad:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 11, 'bold')).pack(side="left")
        
        self.cantidad_var = tk.StringVar()
        cantidad_entry = tk.Entry(cantidad_frame, textvariable=self.cantidad_var,
                                 font=('Segoe UI', 11), width=15)
        cantidad_entry.pack(side="left", padx=(10, 0))
        cantidad_entry.bind('<KeyRelease>', self.validar_numero)
        
        # Motivo
        tk.Label(ajuste_frame, text="Motivo del Ajuste:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 11, 'bold')).pack(anchor="w", padx=30, pady=(10, 5))
        
        self.motivo_var = tk.StringVar()
        motivo_combo = ttk.Combobox(ajuste_frame, textvariable=self.motivo_var,
                                   font=('Segoe UI', 10), width=35)
        motivo_combo['values'] = [
            'Compra de mercancía',
            'Devolución de cliente',
            'Venta realizada',
            'Producto dañado',
            'Inventario físico',
            'Corrección de error',
            'Otro motivo'
        ]
        motivo_combo.pack(padx=30, pady=(0, 20))
        
        # Botones
        botones_frame = tk.Frame(self.ventana, bg=self.colors['bg_light'])
        botones_frame.pack(pady=20)
        
        btn_aplicar = tk.Button(botones_frame, text="✅ Aplicar Ajuste",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 11, 'bold'), border=0,
                               padx=20, pady=10, cursor="hand2",
                               command=self.aplicar_ajuste)
        btn_aplicar.pack(side="left", padx=(0, 10))
        
        btn_cancelar = tk.Button(botones_frame, text="❌ Cancelar",
                                bg=self.colors['danger'], fg=self.colors['text_light'],
                                font=('Segoe UI', 11, 'bold'), border=0,
                                padx=20, pady=10, cursor="hand2",
                                command=self.ventana.destroy)
        btn_cancelar.pack(side="left")
        
    def validar_numero(self, event):
        """Valida que sea un número entero"""
        valor = event.widget.get()
        if valor:
            try:
                int(valor)
            except ValueError:
                nuevo_valor = re.sub(r'[^\d]', '', valor)
                event.widget.delete(0, tk.END)
                event.widget.insert(0, nuevo_valor)
                
    def aplicar_ajuste(self):
        """Aplica el ajuste de stock"""
        # Validaciones
        if not self.cantidad_var.get():
            messagebox.showerror("Error", "Debe ingresar una cantidad")
            return
            
        if not self.motivo_var.get():
            messagebox.showerror("Error", "Debe seleccionar un motivo")
            return
            
        try:
            cantidad = int(self.cantidad_var.get())
            if cantidad <= 0:
                messagebox.showerror("Error", "La cantidad debe ser mayor a 0")
                return
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un número válido")
            return
            
        # Calcular nuevo stock
        tipo = self.tipo_ajuste.get()
        if tipo == "entrada":
            nuevo_stock = self.stock_actual + cantidad
        elif tipo == "salida":
            nuevo_stock = self.stock_actual - cantidad
            if nuevo_stock < 0:
                respuesta = messagebox.askyesno("Advertencia", 
                    "El stock resultante será negativo. ¿Desea continuar?")
                if not respuesta:
                    return
        else:  # manual
            nuevo_stock = cantidad
            
        # Confirmar operación
        mensaje_confirmacion = (
            f"Producto: {self.nombre}\n"
            f"Stock actual: {self.stock_actual}\n"
            f"Ajuste: {tipo.title()} de {cantidad} unidades\n"
            f"Stock resultante: {nuevo_stock}\n"
            f"Motivo: {self.motivo_var.get()}\n\n"
            "¿Confirma el ajuste?"
        )
        
        if not messagebox.askyesno("Confirmar Ajuste", mensaje_confirmacion):
            return
            
        # Aplicar en base de datos
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Actualizar stock
            cursor.execute('UPDATE productos SET stock = ? WHERE id = ?', 
                          (nuevo_stock, self.producto_id))
            
            # Registrar movimiento (si existe tabla de movimientos)
            # cursor.execute('''
            #     INSERT INTO movimientos_stock (producto_id, tipo, cantidad, stock_anterior, 
            #                                   stock_nuevo, motivo, fecha, usuario)
            #     VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            # ''', (self.producto_id, tipo, cantidad, self.stock_actual, nuevo_stock,
            #       self.motivo_var.get(), datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'usuario'))
            
            conn.commit()
            messagebox.showinfo("Éxito", "Ajuste de stock aplicado correctamente")
            
            # Actualizar tabla
            if self.callback_actualizar:
                self.callback_actualizar()
                
            self.ventana.destroy()
            
        except Exception as e:
            conn.rollback()
            print(f"Error aplicando ajuste: {e}")
            messagebox.showerror("Error", f"No se pudo aplicar el ajuste: {str(e)}")
        finally:
            conn.close()