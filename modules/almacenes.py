
import tkinter as tk
from tkinter import ttk, messagebox
import re

class AlmacenesManager:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        self.almacenes_tree = None
        
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz de almacenes"""
        for widget in parent.winfo_children():
            widget.destroy()
            
        # Título y botón
        title_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        title_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(title_frame, text="🏪 GESTIÓN DE ALMACENES",
                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                font=('Segoe UI', 20, 'bold')).pack(side="left")
        
        tk.Button(title_frame, text="➕ Nuevo Almacén",
                 bg=self.colors['success'], fg=self.colors['text_light'],
                 font=('Segoe UI', 11, 'bold'), border=0, padx=15, pady=8,
                 command=self.nuevo_almacen).pack(side="right")
        
        # Tabla
        tabla_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        columns = ("ID", "Código", "Nombre", "Responsable", "Estado")
        self.almacenes_tree = ttk.Treeview(tabla_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.almacenes_tree.heading(col, text=col)
            
        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.almacenes_tree.yview)
        self.almacenes_tree.configure(yscrollcommand=scrollbar.set)
        
        self.almacenes_tree.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y", pady=20)
        
        # Botones
        botones_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        botones_frame.pack(fill="x", padx=20)
        
        botones = [
            ("✏ Editar", self.colors['warning'], self.editar_almacen),
            ("🗑 Eliminar", self.colors['danger'], self.eliminar_almacen)
        ]
        
        for texto, color, comando in botones:
            tk.Button(botones_frame, text=texto, bg=color, fg=self.colors['text_light'],
                     font=('Segoe UI', 10, 'bold'), border=0, padx=12, pady=6,
                     command=comando).pack(side="left", padx=5)
        
        # Cargar datos
        self.cargar_almacenes()
        
        # Eventos
        self.almacenes_tree.bind('<Double-1>', self.editar_almacen)
        
    def cargar_almacenes(self):
        """Carga almacenes en la tabla"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Crear tabla si no existe
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS almacenes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                nombre TEXT NOT NULL,
                responsable TEXT,
                activo BOOLEAN DEFAULT 1
            )
        ''')
        
        cursor.execute('SELECT id, codigo, nombre, responsable, activo FROM almacenes ORDER BY nombre')
        almacenes = cursor.fetchall()
        
        for item in self.almacenes_tree.get_children():
            self.almacenes_tree.delete(item)
            
        for almacen in almacenes:
            estado = "✅ Activo" if almacen[4] else "❌ Inactivo"
            self.almacenes_tree.insert("", "end", values=(
                almacen[0], almacen[1], almacen[2], almacen[3] or "", estado
            ))
            
        conn.close()
        
    def nuevo_almacen(self):
        """Crear nuevo almacén"""
        FormularioAlmacen(self.db, self.colors, None, self.cargar_almacenes)
        
    def editar_almacen(self, event=None):
        """Editar almacén seleccionado"""
        selection = self.almacenes_tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un almacén")
            return
            
        item = self.almacenes_tree.item(selection[0])
        almacen_id = item['values'][0]
        FormularioAlmacen(self.db, self.colors, almacen_id, self.cargar_almacenes)
        
    def eliminar_almacen(self):
        """Eliminar almacén"""
        selection = self.almacenes_tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un almacén")
            return
            
        item = self.almacenes_tree.item(selection[0])
        almacen_id = item['values'][0]
        nombre = item['values'][2]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar almacén '{nombre}'?"):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('DELETE FROM almacenes WHERE id = ?', (almacen_id,))
                conn.commit()
                messagebox.showinfo("Éxito", "Almacén eliminado")
                self.cargar_almacenes()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Error: {str(e)}")
            finally:
                conn.close()


class FormularioAlmacen:
    def __init__(self, db, colors, almacen_id=None, callback=None):
        self.db = db
        self.colors = colors
        self.almacen_id = almacen_id
        self.callback = callback
        
        self.ventana = tk.Toplevel()
        self.ventana.title("Almacén")
        self.ventana.geometry("600x500")
        self.ventana.grab_set()
        
        self.crear_interfaz()
        
        if almacen_id:
            self.cargar_datos()
            
    def crear_interfaz(self):
        """Crea la interfaz del formulario"""
        # Header
        header = tk.Frame(self.ventana, bg=self.colors['primary'], height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        titulo = "Editar Almacén" if self.almacen_id else "Nuevo Almacén"
        tk.Label(header, text=f"🏪 {titulo}",
                bg=self.colors['primary'], fg=self.colors['text_light'],
                font=('Segoe UI', 14, 'bold')).pack(pady=15)
        
        # Formulario
        form_frame = tk.Frame(self.ventana, bg=self.colors['bg_light'])
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Variables
        self.codigo_var = tk.StringVar()
        self.nombre_var = tk.StringVar()
        self.responsable_var = tk.StringVar()
        self.activo_var = tk.BooleanVar(value=True)
        
        # Campos
        tk.Label(form_frame, text="Código:", bg=self.colors['bg_light']).pack(anchor="w")
        tk.Entry(form_frame, textvariable=self.codigo_var, width=40).pack(fill="x", pady=(0, 10))
        
        tk.Label(form_frame, text="Nombre:", bg=self.colors['bg_light']).pack(anchor="w")
        tk.Entry(form_frame, textvariable=self.nombre_var, width=40).pack(fill="x", pady=(0, 10))
        
        tk.Label(form_frame, text="Responsable:", bg=self.colors['bg_light']).pack(anchor="w")
        tk.Entry(form_frame, textvariable=self.responsable_var, width=40).pack(fill="x", pady=(0, 10))
        
        tk.Checkbutton(form_frame, text="Activo", variable=self.activo_var,
                      bg=self.colors['bg_light']).pack(anchor="w", pady=10)
        
        # Botones
        botones_frame = tk.Frame(form_frame, bg=self.colors['bg_light'])
        botones_frame.pack(fill="x", pady=20)
        
        tk.Button(botones_frame, text="Cancelar", bg=self.colors['secondary'], 
                 fg=self.colors['text_light'], command=self.ventana.destroy).pack(side="left")
        
        tk.Button(botones_frame, text="Guardar", bg=self.colors['success'], 
                 fg=self.colors['text_light'], command=self.guardar).pack(side="right")
        
    def cargar_datos(self):
        """Carga datos del almacén para editar"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT codigo, nombre, responsable, activo FROM almacenes WHERE id = ?',
                      (self.almacen_id,))
        
        almacen = cursor.fetchone()
        if almacen:
            self.codigo_var.set(almacen[0])
            self.nombre_var.set(almacen[1])
            self.responsable_var.set(almacen[2] or '')
            self.activo_var.set(bool(almacen[3]))
            
        conn.close()
        
    def guardar(self):
        """Guarda el almacén"""
        if not self.codigo_var.get().strip() or not self.nombre_var.get().strip():
            messagebox.showerror("Error", "Código y nombre son obligatorios")
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            datos = (
                self.codigo_var.get().strip(),
                self.nombre_var.get().strip(),
                self.responsable_var.get().strip() or None,
                self.activo_var.get()
            )
            
            if self.almacen_id:
                cursor.execute('''
                    UPDATE almacenes SET codigo = ?, nombre = ?, responsable = ?, activo = ?
                    WHERE id = ?
                ''', datos + (self.almacen_id,))
            else:
                cursor.execute('''
                    INSERT INTO almacenes (codigo, nombre, responsable, activo)
                    VALUES (?, ?, ?, ?)
                ''', datos)
                
            conn.commit()
            messagebox.showinfo("Éxito", "Almacén guardado correctamente")
            
            if self.callback:
                self.callback()
                
            self.ventana.destroy()
            
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Error: {str(e)}")
        finally:
            conn.close()