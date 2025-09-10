
import tkinter as tk
from tkinter import ttk, messagebox
import re

class ProvedoresManager:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        self.provedores_tree = None
        
    def mostrar_interfaz(self, parent):
        """Muestra la interfaz de provedores"""
        for widget in parent.winfo_children():
            widget.destroy()
            
        # Título y botón
        title_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        title_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(title_frame, text="🏢 GESTIÓN DE PROVEDORES",
                bg=self.colors['bg_light'], fg=self.colors['text_dark'],
                font=('Segoe UI', 20, 'bold')).pack(side="left")
        
        tk.Button(title_frame, text="➕ Nuevo Provedor",
                 bg=self.colors['success'], fg=self.colors['text_light'],
                 font=('Segoe UI', 11, 'bold'), border=0, padx=15, pady=8,
                 command=self.nuevo_provedor).pack(side="right")
        
        # Tabla
        tabla_frame = tk.Frame(parent, bg=self.colors['bg_card'], relief="solid", bd=1)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        columns = ("ID", "Código", "Nombre", "Contacto", "Teléfono", "Email", "Estado")
        self.provedores_tree = ttk.Treeview(tabla_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.provedores_tree.heading(col, text=col)
            
        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.provedores_tree.yview)
        self.provedores_tree.configure(yscrollcommand=scrollbar.set)
        
        self.provedores_tree.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y", pady=20)
        
        # Botones
        botones_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        botones_frame.pack(fill="x", padx=20)
        
        botones = [
            ("✏ Editar", self.colors['warning'], self.editar_provedor),
            ("🗑 Eliminar", self.colors['danger'], self.eliminar_provedor)
        ]
        
        for texto, color, comando in botones:
            tk.Button(botones_frame, text=texto, bg=color, fg=self.colors['text_light'],
                     font=('Segoe UI', 10, 'bold'), border=0, padx=12, pady=6,
                     command=comando).pack(side="left", padx=5)
        
        # Cargar datos
        self.cargar_provedores()
        
        # Eventos
        self.provedores_tree.bind('<Double-1>', self.editar_provedor)
        
    def cargar_provedores(self):
        """Carga provedores en la tabla"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Crear tabla si no existe
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS provedores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                nombre TEXT NOT NULL,
                contacto TEXT,
                telefono TEXT,
                email TEXT,
                activo BOOLEAN DEFAULT 1
            )
        ''')
        
        cursor.execute('SELECT id, codigo, nombre, contacto, telefono, email, activo FROM provedores ORDER BY nombre')
        provedores = cursor.fetchall()
        
        for item in self.provedores_tree.get_children():
            self.provedores_tree.delete(item)
            
        for provedor in provedores:
            estado = "✅ Activo" if provedor[6] else "❌ Inactivo"
            self.provedores_tree.insert("", "end", values=(
                provedor[0], provedor[1], provedor[2], 
                provedor[3] or "", provedor[4] or "", 
                provedor[5] or "", estado
            ))
            
        conn.close()
        
    def nuevo_provedor(self):
        """Crear nuevo provedor"""
        FormularioProvedor(self.db, self.colors, None, self.cargar_provedores)
        
    def editar_provedor(self, event=None):
        """Editar provedor seleccionado"""
        selection = self.provedores_tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un provedor")
            return
            
        item = self.provedores_tree.item(selection[0])
        provedor_id = item['values'][0]
        FormularioProvedor(self.db, self.colors, provedor_id, self.cargar_provedores)
        
    def eliminar_provedor(self):
        """Eliminar provedor"""
        selection = self.provedores_tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un provedor")
            return
            
        item = self.provedores_tree.item(selection[0])
        provedor_id = item['values'][0]
        nombre = item['values'][2]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar provedor '{nombre}'?"):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('DELETE FROM provedores WHERE id = ?', (provedor_id,))
                conn.commit()
                messagebox.showinfo("Éxito", "Provedor eliminado")
                self.cargar_provedores()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Error: {str(e)}")
            finally:
                conn.close()


class FormularioProvedor:
    def __init__(self, db, colors, provedor_id=None, callback=None):
        self.db = db
        self.colors = colors
        self.provedor_id = provedor_id
        self.callback = callback
        
        self.ventana = tk.Toplevel()
        self.ventana.title("Provedor")
        self.ventana.geometry("600x500")
        self.ventana.grab_set()
        
        self.crear_interfaz()
        
        if provedor_id:
            self.cargar_datos()
            
    def crear_interfaz(self):
        """Crea la interfaz del formulario"""
        # Header
        header = tk.Frame(self.ventana, bg=self.colors['primary'], height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        titulo = "Editar Provedor" if self.provedor_id else "Nuevo Provedor"
        tk.Label(header, text=f"🏢 {titulo}",
                bg=self.colors['primary'], fg=self.colors['text_light'],
                font=('Segoe UI', 14, 'bold')).pack(pady=15)
        
        # Formulario
        form_frame = tk.Frame(self.ventana, bg=self.colors['bg_light'])
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Variables
        self.codigo_var = tk.StringVar()
        self.nombre_var = tk.StringVar()
        self.contacto_var = tk.StringVar()
        self.telefono_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.activo_var = tk.BooleanVar(value=True)
        
        # Campos
        campos = [
            ("Código:", self.codigo_var),
            ("Nombre:", self.nombre_var),
            ("Contacto:", self.contacto_var),
            ("Teléfono:", self.telefono_var),
            ("Email:", self.email_var)
        ]
        
        for label, var in campos:
            tk.Label(form_frame, text=label, bg=self.colors['bg_light']).pack(anchor="w")
            tk.Entry(form_frame, textvariable=var, width=50).pack(fill="x", pady=(0, 10))
        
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
        """Carga datos del provedor para editar"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT codigo, nombre, contacto, telefono, email, activo FROM provedores WHERE id = ?',
                      (self.provedor_id,))
        
        provedor = cursor.fetchone()
        if provedor:
            self.codigo_var.set(provedor[0])
            self.nombre_var.set(provedor[1])
            self.contacto_var.set(provedor[2] or '')
            self.telefono_var.set(provedor[3] or '')
            self.email_var.set(provedor[4] or '')
            self.activo_var.set(bool(provedor[5]))
            
        conn.close()
        
    def guardar(self):
        """Guarda el provedor"""
        if not self.codigo_var.get().strip() or not self.nombre_var.get().strip():
            messagebox.showerror("Error", "Código y nombre son obligatorios")
            return
            
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            datos = (
                self.codigo_var.get().strip(),
                self.nombre_var.get().strip(),
                self.contacto_var.get().strip() or None,
                self.telefono_var.get().strip() or None,
                self.email_var.get().strip() or None,
                self.activo_var.get()
            )
            
            if self.provedor_id:
                cursor.execute('''
                    UPDATE provedores SET codigo = ?, nombre = ?, contacto = ?, 
                           telefono = ?, email = ?, activo = ? WHERE id = ?
                ''', datos + (self.provedor_id,))
            else:
                cursor.execute('''
                    INSERT INTO provedores (codigo, nombre, contacto, telefono, email, activo)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', datos)
                
            conn.commit()
            messagebox.showinfo("Éxito", "Provedor guardado correctamente")
            
            if self.callback:
                self.callback()
                
            self.ventana.destroy()
            
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Error: {str(e)}")
        finally:
            conn.close()