import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, timezone
from tkcalendar import DateEntry
import sqlite3

class ReportesManager:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz principal de reportes"""
        # Título
        title_label = tk.Label(parent, text="REPORTES Y ESTADÍSTICAS",
                              bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(pady=(0, 30))
        
        # Frame principal
        main_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        main_frame.pack(fill="both", expand=True)
        
        # Panel de filtros
        self.crear_panel_filtros(main_frame)
        
        # Notebook para diferentes tipos de reportes
        self.crear_notebook_reportes(main_frame)
        
    def crear_panel_filtros(self, parent):
        """Crea el panel de filtros de fecha"""
        filter_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        filter_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        title_filter = tk.Label(filter_frame, text="Filtros de Fecha",
                               bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                               font=('Segoe UI', 14, 'bold'))
        title_filter.pack(pady=(15, 10))
        
        # Frame para los controles de fecha
        controls_frame = tk.Frame(filter_frame, bg=self.colors['bg_card'])
        controls_frame.pack(fill="x", padx=20, pady=(0, 15))
        
       # Fecha desde
        tk.Label(controls_frame, text="Desde:",
            bg=self.colors['bg_card'], fg=self.colors['text_dark'],
            font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, sticky="w", padx=(0, 5))

        self.fecha_desde = DateEntry(
            controls_frame, width=12, font=('Segoe UI', 10),
            date_pattern='dd/MM/yyyy',
            background='darkblue', foreground='white', borderwidth=2
        )
        self.fecha_desde.set_date(datetime.now(timezone.utc).replace(day=1))
        self.fecha_desde.grid(row=0, column=1, padx=(0, 20))

        # Fecha hasta
        tk.Label(controls_frame, text="Hasta:",
            bg=self.colors['bg_card'], fg=self.colors['text_dark'],
            font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, sticky="w", padx=(0, 5))

        self.fecha_hasta = DateEntry(
            controls_frame, width=12, font=('Segoe UI', 10),
            date_pattern='dd/MM/yyyy',
            background='darkblue', foreground='white', borderwidth=2
        )
        self.fecha_hasta.set_date(datetime.now(timezone.utc))
        self.fecha_hasta.grid(row=0, column=3, padx=(0, 20))
        
        # Botones de período predefinido
        tk.Label(controls_frame, text="Período:",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 10, 'bold')).grid(row=0, column=4, sticky="w", padx=(0, 5))
        
        btn_hoy = tk.Button(controls_frame, text="Hoy",
                           bg=self.colors['accent'], fg=self.colors['text_light'],
                           font=('Segoe UI', 8, 'bold'), border=0,
                           padx=10, pady=3, cursor="hand2",
                           command=self.periodo_hoy)
        btn_hoy.grid(row=0, column=5, padx=2)
        
        btn_semana = tk.Button(controls_frame, text="Semana",
                              bg=self.colors['accent'], fg=self.colors['text_light'],
                              font=('Segoe UI', 8, 'bold'), border=0,
                              padx=10, pady=3, cursor="hand2",
                              command=self.periodo_semana)
        btn_semana.grid(row=0, column=6, padx=2)
        
        btn_mes = tk.Button(controls_frame, text="Mes",
                           bg=self.colors['accent'], fg=self.colors['text_light'],
                           font=('Segoe UI', 8, 'bold'), border=0,
                           padx=10, pady=3, cursor="hand2",
                           command=self.periodo_mes)
        btn_mes.grid(row=0, column=7, padx=2)
        
        # Botón generar
        btn_generar = tk.Button(controls_frame, text="GENERAR REPORTES",
                               bg=self.colors['success'], fg=self.colors['text_light'],
                               font=('Segoe UI', 10, 'bold'), border=0,
                               padx=20, pady=8, cursor="hand2",
                               command=self.generar_todos_reportes)
        btn_generar.grid(row=0, column=8, padx=(20, 0))
        
    def crear_notebook_reportes(self, parent):
        """Crea el notebook con diferentes tipos de reportes"""
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Pestaña Resumen General
        self.frame_resumen = tk.Frame(self.notebook, bg=self.colors['bg_light'])
        self.notebook.add(self.frame_resumen, text="Resumen General")
        
        # Pestaña Ventas
        self.frame_ventas = tk.Frame(self.notebook, bg=self.colors['bg_light'])
        self.notebook.add(self.frame_ventas, text="Reportes de Ventas")
        
        # Pestaña Servicios
        self.frame_servicios = tk.Frame(self.notebook, bg=self.colors['bg_light'])
        self.notebook.add(self.frame_servicios, text="Reportes de Servicios")
        
        # Pestaña Clientes
        self.frame_clientes = tk.Frame(self.notebook, bg=self.colors['bg_light'])
        self.notebook.add(self.frame_clientes, text="Reportes de Clientes")
        
        # Pestaña Productos
        self.frame_productos = tk.Frame(self.notebook, bg=self.colors['bg_light'])
        self.notebook.add(self.frame_productos, text="Inventario y Productos")
        
        # Generar reportes iniciales
        self.generar_todos_reportes()
        
    def periodo_hoy(self):
        """Establece el período a hoy"""
        hoy = datetime.now().strftime('%d/%m/%Y')
        self.fecha_desde.delete(0, tk.END)
        self.fecha_desde.insert(0, hoy)
        self.fecha_hasta.delete(0, tk.END)
        self.fecha_hasta.insert(0, hoy)
        
    def periodo_semana(self):
        """Establece el período a esta semana"""
        hoy = datetime.now()
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        self.fecha_desde.delete(0, tk.END)
        self.fecha_desde.insert(0, inicio_semana.strftime('%d/%m/%Y'))
        self.fecha_hasta.delete(0, tk.END)
        self.fecha_hasta.insert(0, hoy.strftime('%d/%m/%Y'))
        
    def periodo_mes(self):
        """Establece el período a este mes"""
        hoy = datetime.now()
        primer_dia = hoy.replace(day=1)
        self.fecha_desde.delete(0, tk.END)
        self.fecha_desde.insert(0, primer_dia.strftime('%d/%m/%Y'))
        self.fecha_hasta.delete(0, tk.END)
        self.fecha_hasta.insert(0, hoy.strftime('%d/%m/%Y'))
        
    def validar_fechas(self):
        """Valida y convierte las fechas ingresadas"""
        try:
            fecha_desde_str = self.fecha_desde.get().strip()
            fecha_hasta_str = self.fecha_hasta.get().strip()
            
            fecha_desde = datetime.strptime(fecha_desde_str, '%d/%m/%Y')
            fecha_hasta = datetime.strptime(fecha_hasta_str, '%d/%m/%Y')
            
            if fecha_desde > fecha_hasta:
                messagebox.showerror("Error", "La fecha 'Desde' no puede ser mayor que la fecha 'Hasta'")
                return None, None
                
            return fecha_desde.strftime('%Y-%m-%d'), fecha_hasta.strftime('%Y-%m-%d')
            
        except ValueError:
            messagebox.showerror("Error", "Formato de fecha inválido. Use DD/MM/YYYY")
            return None, None
            
    def generar_todos_reportes(self):
        """Genera todos los reportes"""
        fecha_desde, fecha_hasta = self.validar_fechas()
        if not fecha_desde or not fecha_hasta:
            return
            
        self.generar_resumen_general(fecha_desde, fecha_hasta)
        self.generar_reporte_ventas(fecha_desde, fecha_hasta)
        self.generar_reporte_servicios(fecha_desde, fecha_hasta)
        self.generar_reporte_clientes(fecha_desde, fecha_hasta)
        self.generar_reporte_productos()
        
    def generar_resumen_general(self, fecha_desde, fecha_hasta):
        """Genera el resumen general"""
        # Limpiar frame
        for widget in self.frame_resumen.winfo_children():
            widget.destroy()
            
        # Obtener datos
        datos = self.obtener_datos_resumen(fecha_desde, fecha_hasta)
        
        # Crear tarjetas de resumen
        cards_frame = tk.Frame(self.frame_resumen, bg=self.colors['bg_light'])
        cards_frame.pack(fill="x", pady=20)
        
        # Tarjetas principales
        tarjetas = [
            ("Total Ventas", f"₡{datos['total_ventas']:,}", self.colors['success']),
            ("Número de Ventas", str(datos['num_ventas']), self.colors['accent']),
            ("Servicios Prestados", str(datos['servicios_prestados']), self.colors['warning']),
            ("Nuevos Clientes", str(datos['nuevos_clientes']), self.colors['primary'])
        ]
        
        for i, (titulo, valor, color) in enumerate(tarjetas):
            card = tk.Frame(cards_frame, bg=self.colors['bg_card'], 
                           relief="solid", bd=1, width=200, height=100)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="ew")
            card.pack_propagate(False)
            
            cards_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=valor, bg=self.colors['bg_card'],
                    fg=color, font=('Segoe UI', 18, 'bold')).pack(pady=(15, 5))
            
            tk.Label(card, text=titulo, bg=self.colors['bg_card'],
                    fg=self.colors['text_dark'], font=('Segoe UI', 10)).pack()
                    
        # Gráfico de ventas por día (tabla)
        self.crear_grafico_ventas_diarias(self.frame_resumen, fecha_desde, fecha_hasta)
        
    def crear_grafico_ventas_diarias(self, parent, fecha_desde, fecha_hasta):
        """Crea un 'gráfico' de ventas diarias usando tabla"""
        ventas_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        ventas_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        tk.Label(ventas_frame, text="Ventas por Día",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 14, 'bold')).pack(pady=(15, 10))
        
        # Tabla de ventas diarias
        columns = ('Fecha', 'Número de Ventas', 'Total Vendido')
        tree = ttk.Treeview(ventas_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor='center')
        
        # Obtener datos de ventas diarias
        ventas_diarias = self.obtener_ventas_diarias(fecha_desde, fecha_hasta)
        
        for fecha, num_ventas, total in ventas_diarias:
            fecha_formato = datetime.strptime(fecha, '%Y-%m-%d').strftime('%d/%m/%Y')
            tree.insert('', 'end', values=(fecha_formato, num_ventas, f"₡{total:,}"))
        
        tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
    def generar_reporte_ventas(self, fecha_desde, fecha_hasta):
        """Genera el reporte de ventas"""
        # Limpiar frame
        for widget in self.frame_ventas.winfo_children():
            widget.destroy()
            
        # Título
        tk.Label(self.frame_ventas, text="Reporte Detallado de Ventas",
                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                font=('Segoe UI', 16, 'bold')).pack(pady=(20, 15))
        
        # Tabla de ventas
        ventas_frame = tk.Frame(self.frame_ventas, bg=self.colors['bg_card'], relief="solid", bd=1)
        ventas_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        columns = ('ID', 'Fecha', 'Cliente', 'Total', 'Método Pago', 'Vendedor')
        tree = ttk.Treeview(ventas_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(ventas_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Obtener ventas
        ventas = self.obtener_ventas_detalladas(fecha_desde, fecha_hasta)
        
        total_general = 0
        for venta in ventas:
            fecha_formato = datetime.strptime(venta[1], '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y %H:%M')
            tree.insert('', 'end', values=(
                venta[0], fecha_formato, venta[2], f"₡{venta[3]:,}", venta[4], venta[5]
            ))
            total_general += venta[3]
        
        tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)
        
        # Total general
        total_frame = tk.Frame(self.frame_ventas, bg=self.colors['bg_light'])
        total_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(total_frame, text=f"TOTAL GENERAL: ₡{total_general:,}",
                bg=self.colors['bg_light'], fg=self.colors['success'],
                font=('Segoe UI', 14, 'bold')).pack(anchor="e")
        
    def generar_reporte_servicios(self, fecha_desde, fecha_hasta):
        """Genera el reporte de servicios"""
        # Limpiar frame
        for widget in self.frame_servicios.winfo_children():
            widget.destroy()
            
        # Título
        tk.Label(self.frame_servicios, text="Reporte de Servicios Más Solicitados",
                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                font=('Segoe UI', 16, 'bold')).pack(pady=(20, 15))
        
        # Tabla de servicios
        servicios_frame = tk.Frame(self.frame_servicios, bg=self.colors['bg_card'], relief="solid", bd=1)
        servicios_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        columns = ('Servicio', 'Veces Vendido', 'Ingresos Generados', 'Promedio por Servicio')
        tree = ttk.Treeview(servicios_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor='center')
        
        # Obtener estadísticas de servicios
        servicios_stats = self.obtener_estadisticas_servicios(fecha_desde, fecha_hasta)
        
        for servicio in servicios_stats:
            promedio = servicio[2] / servicio[1] if servicio[1] > 0 else 0
            tree.insert('', 'end', values=(
                servicio[0], servicio[1], f"₡{servicio[2]:,}", f"₡{promedio:,.2f}"
            ))
        
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
    def generar_reporte_clientes(self, fecha_desde, fecha_hasta):
        """Genera el reporte de clientes"""
        # Limpiar frame
        for widget in self.frame_clientes.winfo_children():
            widget.destroy()
            
        # Título
        tk.Label(self.frame_clientes, text="Reporte de Clientes",
                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                font=('Segoe UI', 16, 'bold')).pack(pady=(20, 15))
        
        # Estadísticas de clientes
        stats_frame = tk.Frame(self.frame_clientes, bg=self.colors['bg_card'], relief="solid", bd=1)
        stats_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        tk.Label(stats_frame, text="Estadísticas Generales",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 14, 'bold')).pack(pady=(15, 10))
        
        # Obtener estadísticas
        stats_clientes = self.obtener_estadisticas_clientes(fecha_desde, fecha_hasta)
        
        stats_text = f"""Total de clientes registrados: {stats_clientes['total_clientes']}
Clientes activos (con compras): {stats_clientes['clientes_activos']}
Nuevos clientes en el período: {stats_clientes['nuevos_clientes']}
Cliente con más compras: {stats_clientes['top_cliente_nombre']} ({stats_clientes['top_cliente_compras']} compras)
Promedio de gasto por cliente: ₡{stats_clientes['promedio_gasto']:,.2f}"""
        
        tk.Label(stats_frame, text=stats_text,
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 11), justify="left").pack(pady=(0, 15))
        
        # Top 10 clientes
        top_frame = tk.Frame(self.frame_clientes, bg=self.colors['bg_card'], relief="solid", bd=1)
        top_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        tk.Label(top_frame, text="Top 10 Clientes por Ventas",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 14, 'bold')).pack(pady=(15, 10))
        
        columns = ('Cliente', 'Total Compras', 'Número de Ventas', 'Última Compra')
        tree = ttk.Treeview(top_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor='center')
        
        # Obtener top clientes
        top_clientes = self.obtener_top_clientes(fecha_desde, fecha_hasta)
        
        for cliente in top_clientes:
            ultima_compra = datetime.strptime(cliente[3], '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y') if cliente[3] else 'N/A'
            tree.insert('', 'end', values=(
                cliente[0], f"₡{cliente[1]:,}", cliente[2], ultima_compra
            ))
        
        tree.pack(fill="both", expand=True, padx=10, pady=(0, 15))
        
    def generar_reporte_productos(self):
        """Genera el reporte de inventario y productos"""
        # Limpiar frame
        for widget in self.frame_productos.winfo_children():
            widget.destroy()
            
        # Título
        tk.Label(self.frame_productos, text="Reporte de Inventario y Productos",
                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                font=('Segoe UI', 16, 'bold')).pack(pady=(20, 15))
        
        # Alertas de stock
        alertas_frame = tk.Frame(self.frame_productos, bg=self.colors['bg_card'], relief="solid", bd=1)
        alertas_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        tk.Label(alertas_frame, text="⚠️ Alertas de Stock Bajo",
                bg=self.colors['bg_card'], fg=self.colors['danger'],
                font=('Segoe UI', 14, 'bold')).pack(pady=(15, 10))
        
        # Productos con stock bajo
        productos_bajo_stock = self.obtener_productos_bajo_stock()
        
        if productos_bajo_stock:
            columns = ('Código', 'Producto', 'Stock Actual', 'Stock Mínimo', 'Estado')
            tree_alertas = ttk.Treeview(alertas_frame, columns=columns, show='headings', height=6)
            
            for col in columns:
                tree_alertas.heading(col, text=col)
                tree_alertas.column(col, width=120, anchor='center')
            
            for producto in productos_bajo_stock:
                estado = "CRÍTICO" if producto[2] == 0 else "BAJO"
                tree_alertas.insert('', 'end', values=(
                    producto[0], producto[1], producto[2], producto[3], estado
                ))
            
            tree_alertas.pack(fill="x", padx=10, pady=(0, 15))
        else:
            tk.Label(alertas_frame, text="✅ Todos los productos tienen stock suficiente",
                    bg=self.colors['bg_card'], fg=self.colors['success'],
                    font=('Segoe UI', 11)).pack(pady=(0, 15))
        
        # Inventario general
        inventario_frame = tk.Frame(self.frame_productos, bg=self.colors['bg_card'], relief="solid", bd=1)
        inventario_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        tk.Label(inventario_frame, text="Inventario General",
                bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                font=('Segoe UI', 14, 'bold')).pack(pady=(15, 10))
        
        columns = ('Código', 'Producto', 'Stock', 'Precio Venta', 'Valor Inventario')
        tree_inventario = ttk.Treeview(inventario_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            tree_inventario.heading(col, text=col)
            tree_inventario.column(col, width=120, anchor='center')
        
        # Scrollbar
        scrollbar_inv = ttk.Scrollbar(inventario_frame, orient="vertical", command=tree_inventario.yview)
        tree_inventario.configure(yscrollcommand=scrollbar_inv.set)
        
        # Obtener inventario
        inventario = self.obtener_inventario_completo()
        
        valor_total_inventario = 0
        for producto in inventario:
            valor_producto = producto[2] * producto[3]
            valor_total_inventario += valor_producto
            tree_inventario.insert('', 'end', values=(
                producto[0], producto[1], producto[2], f"₡{producto[3]:,}", f"₡{valor_producto:,}"
            ))
        
        tree_inventario.pack(side="left", fill="both", expand=True, padx=10, pady=(0, 10))
        scrollbar_inv.pack(side="right", fill="y", pady=(0, 10))
        
        # Valor total del inventario
        tk.Label(inventario_frame, text=f"VALOR TOTAL DEL INVENTARIO: ₡{valor_total_inventario:,}",
                bg=self.colors['bg_card'], fg=self.colors['success'],
                font=('Segoe UI', 12, 'bold')).pack(pady=10)
        
    # Métodos para obtener datos de la base de datos
    def obtener_datos_resumen(self, fecha_desde, fecha_hasta):
        """Obtiene datos para el resumen general"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Total de ventas
            cursor.execute('''
                SELECT COALESCE(SUM(total), 0), COUNT(*)
                FROM ventas 
                WHERE DATE(fecha_venta) BETWEEN ? AND ?
            ''', (fecha_desde, fecha_hasta))
            total_ventas, num_ventas = cursor.fetchone()
            
            # Servicios prestados
            cursor.execute('''
                SELECT COUNT(*)
                FROM detalle_ventas dv
                JOIN ventas v ON dv.venta_id = v.id
                WHERE dv.tipo = 'servicio' AND DATE(v.fecha_venta) BETWEEN ? AND ?
            ''', (fecha_desde, fecha_hasta))
            servicios_prestados = cursor.fetchone()[0]
            
            # Nuevos clientes
            cursor.execute('''
                SELECT COUNT(*)
                FROM clientes 
                WHERE DATE(fecha_registro) BETWEEN ? AND ?
            ''', (fecha_desde, fecha_hasta))
            nuevos_clientes = cursor.fetchone()[0]
            
            return {
                'total_ventas': total_ventas or 0,
                'num_ventas': num_ventas or 0,
                'servicios_prestados': servicios_prestados or 0,
                'nuevos_clientes': nuevos_clientes or 0
            }
        except Exception as e:
            print(f"Error obteniendo datos de resumen: {e}")
            return {
                'total_ventas': 0,
                'num_ventas': 0,
                'servicios_prestados': 0,
                'nuevos_clientes': 0
            }
        finally:
            conn.close()
            
    def obtener_ventas_diarias(self, fecha_desde, fecha_hasta):
        """Obtiene ventas agrupadas por día"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT DATE(fecha_venta) as fecha, COUNT(*) as num_ventas, COALESCE(SUM(total), 0) as total
                FROM ventas 
                WHERE DATE(fecha_venta) BETWEEN ? AND ?
                GROUP BY DATE(fecha_venta)
                ORDER BY DATE(fecha_venta)
            ''', (fecha_desde, fecha_hasta))
            
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo ventas diarias: {e}")
            return []
        finally:
            conn.close()
            
    def obtener_ventas_detalladas(self, fecha_desde, fecha_hasta):
        """Obtiene ventas detalladas"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT v.id, v.fecha_venta, 
                       COALESCE(c.nombre || ' ' || c.apellidos, 'Cliente General') as cliente,
                       v.total, v.metodo_pago, v.vendedor
                FROM ventas v
                LEFT JOIN clientes c ON v.cliente_id = c.id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                ORDER BY v.fecha_venta DESC
            ''', (fecha_desde, fecha_hasta))
            
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo ventas detalladas: {e}")
            return []
        finally:
            conn.close()
            
    def obtener_estadisticas_servicios(self, fecha_desde, fecha_hasta):
        """Obtiene estadísticas de servicios"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT s.nombre, 
                       COUNT(dv.id) as veces_vendido,
                       COALESCE(SUM(dv.subtotal), 0) as ingresos
                FROM servicios s
                LEFT JOIN detalle_ventas dv ON s.id = dv.item_id AND dv.tipo = 'servicio'
                LEFT JOIN ventas v ON dv.venta_id = v.id
                WHERE v.id IS NULL OR DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY s.id, s.nombre
                HAVING veces_vendido > 0
                ORDER BY veces_vendido DESC, ingresos DESC
            ''', (fecha_desde, fecha_hasta))
            
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo estadísticas de servicios: {e}")
            return []
        finally:
            conn.close()
            
    def obtener_estadisticas_clientes(self, fecha_desde, fecha_hasta):
        """Obtiene estadísticas generales de clientes"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Total de clientes
            cursor.execute('SELECT COUNT(*) FROM clientes')
            total_clientes = cursor.fetchone()[0]
            
            # Clientes activos (con compras en el período)
            cursor.execute('''
                SELECT COUNT(DISTINCT v.cliente_id)
                FROM ventas v
                WHERE v.cliente_id IS NOT NULL AND DATE(v.fecha_venta) BETWEEN ? AND ?
            ''', (fecha_desde, fecha_hasta))
            clientes_activos = cursor.fetchone()[0]
            
            # Nuevos clientes
            cursor.execute('''
                SELECT COUNT(*)
                FROM clientes 
                WHERE DATE(fecha_registro) BETWEEN ? AND ?
            ''', (fecha_desde, fecha_hasta))
            nuevos_clientes = cursor.fetchone()[0]
            
            # Cliente con más compras
            cursor.execute('''
                SELECT c.nombre || ' ' || c.apellidos as nombre, COUNT(v.id) as compras,
                       COALESCE(SUM(v.total), 0) as total_gastado
                FROM clientes c
                JOIN ventas v ON c.id = v.cliente_id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY c.id, c.nombre, c.apellidos
                ORDER BY compras DESC, total_gastado DESC
                LIMIT 1
            ''', (fecha_desde, fecha_hasta))
            
            top_cliente = cursor.fetchone()
            top_cliente_nombre = top_cliente[0] if top_cliente else "N/A"
            top_cliente_compras = top_cliente[1] if top_cliente else 0
            
            # Promedio de gasto por cliente
            cursor.execute('''
                SELECT COALESCE(AVG(v.total), 0)
                FROM ventas v
                WHERE v.cliente_id IS NOT NULL AND DATE(v.fecha_venta) BETWEEN ? AND ?
            ''', (fecha_desde, fecha_hasta))
            promedio_gasto = cursor.fetchone()[0]
            
            return {
                'total_clientes': total_clientes,
                'clientes_activos': clientes_activos,
                'nuevos_clientes': nuevos_clientes,
                'top_cliente_nombre': top_cliente_nombre,
                'top_cliente_compras': top_cliente_compras,
                'promedio_gasto': promedio_gasto
            }
        except Exception as e:
            print(f"Error obteniendo estadísticas de clientes: {e}")
            return {
                'total_clientes': 0,
                'clientes_activos': 0,
                'nuevos_clientes': 0,
                'top_cliente_nombre': "N/A",
                'top_cliente_compras': 0,
                'promedio_gasto': 0
            }
        finally:
            conn.close()
            
    def obtener_top_clientes(self, fecha_desde, fecha_hasta):
        """Obtiene los top 10 clientes por ventas"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT c.nombre || ' ' || c.apellidos as cliente,
                       COALESCE(SUM(v.total), 0) as total_compras,
                       COUNT(v.id) as num_ventas,
                       MAX(v.fecha_venta) as ultima_compra
                FROM clientes c
                LEFT JOIN ventas v ON c.id = v.cliente_id
                WHERE v.id IS NULL OR DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY c.id, c.nombre, c.apellidos
                HAVING total_compras > 0
                ORDER BY total_compras DESC, num_ventas DESC
                LIMIT 10
            ''', (fecha_desde, fecha_hasta))
            
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo top clientes: {e}")
            return []
        finally:
            conn.close()
            
    def obtener_productos_bajo_stock(self):
        """Obtiene productos con stock bajo o crítico"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT codigo, nombre, stock, stock_minimo
                FROM productos 
                WHERE activo = 1 AND stock <= stock_minimo
                ORDER BY stock ASC, nombre
            ''')
            
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo productos bajo stock: {e}")
            return []
        finally:
            conn.close()
            
    def obtener_inventario_completo(self):
        """Obtiene el inventario completo"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT codigo, nombre, stock, precio_venta
                FROM productos 
                WHERE activo = 1
                ORDER BY nombre
            ''')
            
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo inventario completo: {e}")
            return []
        finally:
            conn.close()
            
    def exportar_reporte(self, tipo_reporte):
        """Exporta un reporte a archivo CSV (función futura)"""
        messagebox.showinfo("Exportar", f"Funcionalidad de exportar {tipo_reporte} estará disponible próximamente")
        
    def imprimir_reporte(self, tipo_reporte):
        """Imprime un reporte (función futura)"""
        messagebox.showinfo("Imprimir", f"Funcionalidad de impresión de {tipo_reporte} estará disponible próximamente")