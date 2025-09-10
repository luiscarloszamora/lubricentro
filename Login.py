import tkinter as tk
from tkinter import messagebox


class AutoCareLogin:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AutoCare - Sistema de Acceso")
        self.root.geometry("450x600")
        self.root.resizable(False, False)
        
        # Importar database solo cuando se necesite
        self.db = None
        
        # Centrar ventana
        self.centrar_ventana()
        
        # Colores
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
            'border': '#bdc3c7'
        }
        
        self.crear_interfaz_login()
        
    def get_database(self):
        """Lazy loading de la base de datos"""
        if self.db is None:
            from database import DatabaseManager
            self.db = DatabaseManager()
        return self.db
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def crear_interfaz_login(self):
        """Crea la interfaz de login"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.colors['bg_light'])
        main_frame.pack(fill="both", expand=True)
        
        # Header con logo
        header_frame = tk.Frame(main_frame, bg=self.colors['primary'], height=120)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        # Logo y título
        logo_label = tk.Label(header_frame, text="🚗", bg=self.colors['primary'],
                             fg=self.colors['text_light'], font=('Segoe UI', 40))
        logo_label.pack(pady=(20, 5))
        
        title_label = tk.Label(header_frame, text="AUTOCARE", bg=self.colors['primary'],
                              fg=self.colors['text_light'], font=('Segoe UI', 24, 'bold'))
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="Sistema de Gestión Automotriz",
                                 bg=self.colors['primary'], fg=self.colors['bg_light'],
                                 font=('Segoe UI', 11))
        subtitle_label.pack()
        
        # Contenedor del formulario
        form_container = tk.Frame(main_frame, bg=self.colors['bg_light'])
        form_container.pack(fill="both", expand=True, padx=40, pady=40)
        
        # Tarjeta de login
        login_card = tk.Frame(form_container, bg=self.colors['bg_card'],
                             relief="solid", bd=1)
        login_card.pack(fill="x")
        
        # Título del formulario
        form_title = tk.Label(login_card, text="INICIAR SESIÓN",
                             bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                             font=('Segoe UI', 16, 'bold'))
        form_title.pack(pady=(30, 20))
        
        # Campo usuario
        user_label = tk.Label(login_card, text="Usuario:",
                             bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                             font=('Segoe UI', 11, 'bold'))
        user_label.pack(anchor="w", padx=30, pady=(10, 5))
        
        self.user_entry = tk.Entry(login_card, font=('Segoe UI', 12),
                                  width=25, relief="solid", bd=1)
        self.user_entry.pack(padx=30, pady=(0, 15))
        
        # Campo contraseña
        pass_label = tk.Label(login_card, text="Contraseña:",
                             bg=self.colors['bg_card'], fg=self.colors['text_dark'],
                             font=('Segoe UI', 11, 'bold'))
        pass_label.pack(anchor="w", padx=30, pady=(0, 5))
        
        self.pass_entry = tk.Entry(login_card, font=('Segoe UI', 12),
                                  width=25, show="*", relief="solid", bd=1)
        self.pass_entry.pack(padx=30, pady=(0, 20))
        
        # Botón de login
        login_btn = tk.Button(login_card, text="INICIAR SESIÓN",
                             bg=self.colors['accent'], fg=self.colors['text_light'],
                             font=('Segoe UI', 12, 'bold'), border=0,
                             padx=30, pady=12, cursor="hand2",
                             command=self.validar_login)
        login_btn.pack(pady=(0, 20))
        
        # Bind Enter key
        self.root.bind('<Return>', lambda event: self.validar_login())
        
        # Focus en el campo usuario
        self.user_entry.focus()
        
    def validar_login(self):
        """Valida las credenciales de login"""
        usuario = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()
        
        # Validar campos vacíos
        if not usuario or not password:
            messagebox.showerror("Error", "Por favor ingrese usuario y contraseña")
            return
            
        try:
            # Validar credenciales en la base de datos
            db = self.get_database()
            user_data = db.verify_user(usuario, password)
            
            if user_data:
                messagebox.showinfo("Acceso Exitoso", f"Bienvenido {user_data['nombre']}")
                self.abrir_sistema(user_data)
            else:
                messagebox.showerror("Error de Acceso", "Usuario o contraseña incorrectos")
                self.pass_entry.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"Error al validar usuario: {str(e)}")
            
    def abrir_sistema(self, user_data):
        """Abre el sistema principal según el tipo de usuario"""
        try:
            from main_app import AutoCareDesktop
            
            self.root.withdraw()  # Ocultar ventana de login
            app = AutoCareDesktop(user_data)
            app.ejecutar()
            self.root.quit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al abrir sistema principal: {str(e)}")
            import traceback
            traceback.print_exc()
            
    def ejecutar(self):
        """Ejecuta la aplicación de login"""
        self.root.mainloop()