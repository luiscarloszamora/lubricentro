import sqlite3
import os
from datetime import datetime, timedelta
import hashlib

class DatabaseManager:
    def __init__(self, db_name="bd1.db"):
        self.db_name = db_name
        
    def get_connection(self):
        """Obtiene conexión a la base de datos"""
        return sqlite3.connect(self.db_name)
    
    def initialize_database(self):
        """Inicializa la base de datos con las tablas necesarias"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Crear todas las tablas (como en tu código original)
            self.create_tables(cursor)
            
            conn.commit()
            
            # Actualizar estructura existente si es necesario
            self.update_existing_tables(cursor, conn)
            
            # Insertar datos iniciales
            self.insert_initial_data(cursor, conn)
            
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def create_tables(self, cursor):
        """Crea todas las tablas necesarias (separado para mejor organización)"""
        # Tabla usuarios ACTUALIZADA con ultimo_acceso
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                tipo TEXT NOT NULL,
                nombre TEXT,
                email TEXT,
                telefono TEXT,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ultimo_acceso TIMESTAMP,
                activo BOOLEAN DEFAULT 1,
                configuracion_notificaciones TEXT DEFAULT '{"email": true, "sms": true, "mantenimiento": true, "promociones": true}',
                avatar_path TEXT
            )
        ''')
        
        # Tabla clientes ACTUALIZADA con más campos para perfil
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellidos TEXT NOT NULL,
                cedula TEXT UNIQUE NOT NULL,
                telefono TEXT,
                email TEXT,
                direccion TEXT,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ultimo_acceso TIMESTAMP,
                puntos_fidelidad INTEGER DEFAULT 0,
                total_gastado DECIMAL(10,2) DEFAULT 0,
                avatar_path TEXT,
                configuracion_notificaciones TEXT DEFAULT '{"email": true, "sms": true, "mantenimiento": true, "promociones": true}',
                notas TEXT,
                activo BOOLEAN DEFAULT 1
            )
        ''')
        
        # Tabla vehículos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehiculos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                marca TEXT NOT NULL,
                modelo TEXT NOT NULL,
                año INTEGER,
                placa TEXT UNIQUE NOT NULL,
                color TEXT,
                kilometraje INTEGER,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id)
            )
        ''')
        
        # Tabla servicios ACTUALIZADA
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS servicios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                precio DECIMAL(10,2) NOT NULL,
                duracion_estimada INTEGER, -- en minutos
                activo BOOLEAN DEFAULT 1,
                categoria TEXT DEFAULT 'General',
                imagen_path TEXT
            )
        ''')
        
        # Tabla productos ACTUALIZADA (agregar columna precio para compatibilidad)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                categoria TEXT,
                marca TEXT,
                modelo TEXT,
                precio_compra DECIMAL(10,2) DEFAULT 0,
                precio_venta DECIMAL(10,2) NOT NULL,
                precio DECIMAL(10,2) NOT NULL DEFAULT 0, -- Columna para compatibilidad
                stock INTEGER DEFAULT 0,
                stock_minimo INTEGER DEFAULT 5,
                stock_maximo INTEGER,
                proveedor TEXT,
                ubicacion TEXT,
                activo BOOLEAN DEFAULT 1,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                imagen_path TEXT
            )
        ''')
        
        # Crear trigger para mantener sincronizado precio con precio_venta
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS sync_precio_productos
            AFTER UPDATE OF precio_venta ON productos
            BEGIN
                UPDATE productos SET precio = NEW.precio_venta WHERE id = NEW.id;
            END
        ''')
        
        # Índices para productos (mejora rendimiento)
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_productos_codigo ON productos(codigo)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_productos_categoria ON productos(categoria)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_productos_activo ON productos(activo)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_productos_stock ON productos(stock)')
        
        # Tabla citas ACTUALIZADA
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS citas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                vehiculo_id INTEGER,
                servicio_id INTEGER,
                fecha_cita DATETIME NOT NULL,
                estado TEXT DEFAULT 'programada', -- programada, confirmada, en_proceso, completada, cancelada
                observaciones TEXT,
                tecnico TEXT,
                precio_servicio DECIMAL(10,2),
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                recordatorio_enviado BOOLEAN DEFAULT 0,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id),
                FOREIGN KEY (vehiculo_id) REFERENCES vehiculos (id),
                FOREIGN KEY (servicio_id) REFERENCES servicios (id)
            )
        ''')
        
        # Tabla ventas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ventas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                fecha_venta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                subtotal DECIMAL(10,2) NOT NULL,
                impuesto DECIMAL(10,2) NOT NULL,
                total DECIMAL(10,2) NOT NULL,
                metodo_pago TEXT,
                estado TEXT DEFAULT 'completada',
                vendedor TEXT,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id)
            )
        ''')
        
        # Tabla detalle ventas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detalle_ventas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                venta_id INTEGER,
                tipo TEXT, -- 'producto' o 'servicio'
                item_id INTEGER, -- id del producto o servicio
                cantidad INTEGER NOT NULL,
                precio_unitario DECIMAL(10,2) NOT NULL,
                subtotal DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (venta_id) REFERENCES ventas (id)
            )
        ''')
        
        # Tabla historial servicios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial_servicios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                vehiculo_id INTEGER,
                servicio_id INTEGER,
                fecha_servicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tecnico TEXT,
                observaciones TEXT,
                costo DECIMAL(10,2),
                kilometraje_actual INTEGER,
                proximo_mantenimiento DATE,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id),
                FOREIGN KEY (vehiculo_id) REFERENCES vehiculos (id),
                FOREIGN KEY (servicio_id) REFERENCES servicios (id)
            )
        ''')
        
        # Tabla movimientos de stock (opcional, para historial)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS movimientos_stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER,
                tipo TEXT NOT NULL, -- 'entrada', 'salida', 'ajuste'
                cantidad INTEGER NOT NULL,
                stock_anterior INTEGER NOT NULL,
                stock_nuevo INTEGER NOT NULL,
                motivo TEXT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                usuario TEXT,
                FOREIGN KEY (producto_id) REFERENCES productos (id)
            )
        ''')
        
        # Tabla de configuración del sistema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuracion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clave TEXT UNIQUE NOT NULL,
                valor TEXT,
                descripcion TEXT,
                tipo TEXT, -- 'texto', 'numero', 'booleano', 'json'
                fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de notificaciones/recordatorios ACTUALIZADA
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notificaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL, -- 'cita', 'mantenimiento', 'stock_bajo', 'cumpleaños'
                titulo TEXT NOT NULL,
                mensaje TEXT,
                fecha_programada DATETIME,
                estado TEXT DEFAULT 'pendiente', -- 'pendiente', 'enviada', 'vista', 'cancelada'
                cliente_id INTEGER,
                vehiculo_id INTEGER,
                usuario_id INTEGER,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metodo_envio TEXT, -- 'email', 'sms', 'sistema'
                FOREIGN KEY (cliente_id) REFERENCES clientes (id),
                FOREIGN KEY (vehiculo_id) REFERENCES vehiculos (id),
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        ''')
        
        # Tabla de promociones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS promociones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descripcion TEXT,
                tipo_descuento TEXT, -- 'porcentaje', 'monto_fijo'
                valor_descuento DECIMAL(10,2),
                fecha_inicio DATE,
                fecha_fin DATE,
                activa BOOLEAN DEFAULT 1,
                servicio_id INTEGER,
                categoria_producto TEXT,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (servicio_id) REFERENCES servicios (id)
            )
        ''')
        
        # Tabla de gastos/egresos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gastos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL, -- 'compra_producto', 'pago_servicio', 'nomina', 'otros'
                descripcion TEXT,
                monto DECIMAL(10,2) NOT NULL,
                proveedor TEXT,
                numero_factura TEXT,
                fecha_gasto DATE,
                metodo_pago TEXT,
                usuario_registro TEXT,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de registro de actividades (auditoría)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS log_actividades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT NOT NULL,
                accion TEXT NOT NULL, -- 'login', 'logout', 'crear', 'editar', 'eliminar'
                tabla_afectada TEXT,
                registro_id INTEGER,
                descripcion TEXT,
                ip_address TEXT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Nueva tabla para cambios de contraseña/configuración
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cambios_configuracion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                tipo_cambio TEXT NOT NULL, -- 'password', 'email', 'perfil', 'notificaciones'
                descripcion TEXT,
                fecha_cambio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        ''')
        
    def update_existing_tables(self, cursor, conn):
        """Actualiza tablas existentes para agregar nuevas columnas"""
        try:
            # ===== ACTUALIZAR TABLA USUARIOS =====
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='usuarios'")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(usuarios)")
                columnas_usuarios = [columna[1] for columna in cursor.fetchall()]
                
                
                columnas_usuarios_nuevas = {
                    'ultimo_acceso': 'ALTER TABLE usuarios ADD COLUMN ultimo_acceso TIMESTAMP',
                    'configuracion_notificaciones': 'ALTER TABLE usuarios ADD COLUMN configuracion_notificaciones TEXT DEFAULT \'{"email": true, "sms": true, "mantenimiento": true, "promociones": true}\'',
                    'avatar_path': 'ALTER TABLE usuarios ADD COLUMN avatar_path TEXT'
                }
                
                for columna, sql in columnas_usuarios_nuevas.items():
                    if columna not in columnas_usuarios:
                        try:
                            cursor.execute(sql)
                            print(f"✅ Columna '{columna}' agregada a usuarios")
                        except sqlite3.OperationalError as e:
                            if "duplicate column name" not in str(e):
                                print(f"❌ Error agregando columna '{columna}' a usuarios: {e}")
            
            # ===== ACTUALIZAR TABLA CLIENTES =====
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clientes'")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(clientes)")
                columnas_clientes = [columna[1] for columna in cursor.fetchall()]
                
                
                columnas_clientes_nuevas = {
                    'ultimo_acceso': 'ALTER TABLE clientes ADD COLUMN ultimo_acceso TIMESTAMP',
                    'total_gastado': 'ALTER TABLE clientes ADD COLUMN total_gastado DECIMAL(10,2) DEFAULT 0',
                    'avatar_path': 'ALTER TABLE clientes ADD COLUMN avatar_path TEXT',
                    'configuracion_notificaciones': 'ALTER TABLE clientes ADD COLUMN configuracion_notificaciones TEXT DEFAULT \'{"email": true, "sms": true, "mantenimiento": true, "promociones": true}\'',
                    'notas': 'ALTER TABLE clientes ADD COLUMN notas TEXT',
                    'activo': 'ALTER TABLE clientes ADD COLUMN activo BOOLEAN DEFAULT 1'
                }
                
                for columna, sql in columnas_clientes_nuevas.items():
                    if columna not in columnas_clientes:
                        try:
                            cursor.execute(sql)
                            print(f"✅ Columna '{columna}' agregada a clientes")
                        except sqlite3.OperationalError as e:
                            if "duplicate column name" not in str(e):
                                print(f"❌ Error agregando columna '{columna}' a clientes: {e}")

            # ===== ACTUALIZAR TABLA PRODUCTOS =====
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='productos'")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(productos)")
                columnas_productos = [columna[1] for columna in cursor.fetchall()]
                
            
                # Lista de columnas necesarias y sus definiciones
                columnas_necesarias = {
                    'categoria': 'ALTER TABLE productos ADD COLUMN categoria TEXT',
                    'marca': 'ALTER TABLE productos ADD COLUMN marca TEXT',
                    'modelo': 'ALTER TABLE productos ADD COLUMN modelo TEXT',
                    'precio_compra': 'ALTER TABLE productos ADD COLUMN precio_compra DECIMAL(10,2) DEFAULT 0',
                    'precio': 'ALTER TABLE productos ADD COLUMN precio DECIMAL(10,2) DEFAULT 0', # ← NUEVA COLUMNA
                    'stock_minimo': 'ALTER TABLE productos ADD COLUMN stock_minimo INTEGER DEFAULT 5',
                    'stock_maximo': 'ALTER TABLE productos ADD COLUMN stock_maximo INTEGER',
                    'proveedor': 'ALTER TABLE productos ADD COLUMN proveedor TEXT',
                    'ubicacion': 'ALTER TABLE productos ADD COLUMN ubicacion TEXT',
                    'activo': 'ALTER TABLE productos ADD COLUMN activo BOOLEAN DEFAULT 1',
                    'fecha_creacion': 'ALTER TABLE productos ADD COLUMN fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
                    'fecha_actualizacion': 'ALTER TABLE productos ADD COLUMN fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
                    'imagen_path': 'ALTER TABLE productos ADD COLUMN imagen_path TEXT'
                }
                
                # Agregar columnas faltantes
                for columna, sql in columnas_necesarias.items():
                    if columna not in columnas_productos:
                        try:
                            cursor.execute(sql)
                            
                        except sqlite3.OperationalError as e:
                            if "duplicate column name" not in str(e):
                                print(f"❌ Error agregando columna '{columna}': {e}")
                
                # Sincronizar la columna precio con precio_venta
                try:
                    cursor.execute("UPDATE productos SET precio = precio_venta WHERE precio IS NULL OR precio = 0")
                    
                except Exception as e:
                    print(f"⚠️ Error sincronizando precios: {e}")

            # ===== ACTUALIZAR TABLA SERVICIOS =====
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='servicios'")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(servicios)")
                columnas_servicios = [columna[1] for columna in cursor.fetchall()]
                
                columnas_servicios_nuevas = {
                    'categoria': 'ALTER TABLE servicios ADD COLUMN categoria TEXT DEFAULT "General"',
                    'imagen_path': 'ALTER TABLE servicios ADD COLUMN imagen_path TEXT'
                }
                
                for columna, sql in columnas_servicios_nuevas.items():
                    if columna not in columnas_servicios:
                        try:
                            cursor.execute(sql)
                            print(f"✅ Columna '{columna}' agregada a servicios")
                        except sqlite3.OperationalError as e:
                            if "duplicate column name" not in str(e):
                                print(f"❌ Error agregando columna '{columna}' a servicios: {e}")

            # ===== ACTUALIZAR TABLA CITAS =====
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='citas'")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(citas)")
                columnas_citas = [columna[1] for columna in cursor.fetchall()]
                
                columnas_citas_nuevas = {
                    'precio_servicio': 'ALTER TABLE citas ADD COLUMN precio_servicio DECIMAL(10,2)',
                    'recordatorio_enviado': 'ALTER TABLE citas ADD COLUMN recordatorio_enviado BOOLEAN DEFAULT 0'
                }
                
                for columna, sql in columnas_citas_nuevas.items():
                    if columna not in columnas_citas:
                        try:
                            cursor.execute(sql)
                            
                        except sqlite3.OperationalError as e:
                            if "duplicate column name" not in str(e):
                                print(f"❌ Error agregando columna '{columna}' a citas: {e}")
                
            # Crear índices si no existen
            indices = [
                ('idx_productos_codigo', 'CREATE INDEX IF NOT EXISTS idx_productos_codigo ON productos(codigo)'),
                ('idx_productos_categoria', 'CREATE INDEX IF NOT EXISTS idx_productos_categoria ON productos(categoria)'),
                ('idx_productos_activo', 'CREATE INDEX IF NOT EXISTS idx_productos_activo ON productos(activo)'),
                ('idx_productos_stock', 'CREATE INDEX IF NOT EXISTS idx_productos_stock ON productos(stock)'),
                ('idx_usuarios_username', 'CREATE INDEX IF NOT EXISTS idx_usuarios_username ON usuarios(username)'),
                ('idx_clientes_cedula', 'CREATE INDEX IF NOT EXISTS idx_clientes_cedula ON clientes(cedula)'),
                ('idx_citas_fecha', 'CREATE INDEX IF NOT EXISTS idx_citas_fecha ON citas(fecha_cita)'),
                ('idx_citas_estado', 'CREATE INDEX IF NOT EXISTS idx_citas_estado ON citas(estado)')
            ]
            
            for nombre_indice, sql_indice in indices:
                try:
                    cursor.execute(sql_indice)
                    
                except Exception as e:
                    print(f"⚠️  Error con índice '{nombre_indice}': {e}")
            
            # Actualizar productos existentes con valores por defecto
            cursor.execute("UPDATE productos SET activo = 1 WHERE activo IS NULL")
            cursor.execute("UPDATE productos SET stock_minimo = 5 WHERE stock_minimo IS NULL")
            cursor.execute("UPDATE productos SET precio_compra = 0 WHERE precio_compra IS NULL")
            cursor.execute("UPDATE productos SET categoria = 'Sin categoría' WHERE categoria IS NULL")
            cursor.execute("UPDATE productos SET precio = precio_venta WHERE precio IS NULL OR precio = 0")
            
            # Actualizar clientes existentes
            cursor.execute("UPDATE clientes SET activo = 1 WHERE activo IS NULL")
            cursor.execute("UPDATE clientes SET total_gastado = 0 WHERE total_gastado IS NULL")
            
            conn.commit()
            
            

        except Exception as e:
            print(f"\n❌ Error general: {e}")
            conn.rollback()
    
    def insert_initial_data(self, cursor, conn):
        """Inserta datos iniciales si no existen"""
        # Usuarios iniciales
        usuarios_iniciales = [
            ('admin', self.hash_password('admin123'), 'administrador', 'Administrador', 'admin@autocare.com', '2222-2222'),
            ('gerente', self.hash_password('gerente123'), 'administrador', 'Gerente', 'gerente@autocare.com', '3333-3333')
        ]
        
        for usuario in usuarios_iniciales:
            cursor.execute('''
                INSERT OR IGNORE INTO usuarios (username, password, tipo, nombre, email, telefono)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', usuario)
        
        # Servicios iniciales ACTUALIZADOS con categorías
        servicios_iniciales = [
            ('Cambio de Aceite', 'Cambio de aceite y filtro del motor', 15000, 30, 'Mantenimiento'),
            ('Revisión Técnica', 'Diagnóstico completo del vehículo', 25000, 60, 'Diagnóstico'),
            ('Cambio de Filtros', 'Cambio de filtros de aire, combustible y aceite', 8000, 20, 'Mantenimiento'),
            ('Diagnóstico Electrónico', 'Escaneo computarizado del sistema del vehículo', 12000, 45, 'Diagnóstico'),
            ('Mantenimiento Preventivo', 'Servicio completo de mantenimiento programado', 35000, 120, 'Mantenimiento'),
            ('Asesoría Técnica', 'Consulta especializada', 0, 15, 'Consulta'),
            ('Cambio de Frenos', 'Sustitución de pastillas y discos de freno', 45000, 90, 'Frenos'),
            ('Alineación y Balanceo', 'Alineación de dirección y balanceo de llantas', 18000, 45, 'Llantas'),
            ('Cambio de Batería', 'Reemplazo de batería del vehículo', 5000, 15, 'Electricidad'),
            ('Limpieza de Inyectores', 'Limpieza del sistema de inyección', 25000, 60, 'Motor')
        ]
        
        for servicio in servicios_iniciales:
            cursor.execute('''
                INSERT OR IGNORE INTO servicios (nombre, descripcion, precio, duracion_estimada, categoria)
                VALUES (?, ?, ?, ?, ?)
            ''', servicio)
        
        # Productos iniciales más completos
        productos_iniciales = [
            # (codigo, nombre, descripcion, categoria, marca, modelo, precio_compra, precio_venta, precio, stock, stock_min, stock_max, proveedor, ubicacion)
            ('ACE001', 'Aceite Motor 5W-30 Sintético', 'Aceite sintético premium para motor', 'Aceites', 'Castrol', 'GTX', 8000, 12000, 12000, 50, 10, 100, 'Castrol Corp', 'A-1-1'),
            ('ACE002', 'Aceite Motor 10W-40 Semi-Sintético', 'Aceite semi-sintético estándar', 'Aceites', 'Shell', 'Helix', 6000, 9500, 9500, 40, 8, 80, 'Shell Lubricants', 'A-1-2'),
            ('FIL001', 'Filtro de Aceite Universal', 'Filtro de aceite para motores estándar', 'Filtros', 'Mann Filter', 'W712/75', 2000, 3500, 3500, 30, 5, 60, 'Mann+Hummel', 'B-2-1'),
            ('FIL002', 'Filtro de Aire del Motor', 'Filtro de aire de alta eficiencia', 'Filtros', 'K&N', 'E-2997', 3000, 5000, 5000, 25, 5, 50, 'K&N Engineering', 'B-2-2'),
            ('FRE001', 'Pastillas de Freno Delanteras', 'Pastillas cerámicas premium', 'Frenos', 'Brembo', 'P28048', 25000, 38000, 38000, 15, 3, 30, 'Brembo SpA', 'C-3-1'),
            ('BAT001', 'Batería 12V 60Ah', 'Batería libre de mantenimiento', 'Electricidad', 'Bosch', 'S4026', 45000, 65000, 65000, 10, 3, 20, 'Bosch Automotive', 'E-5-1')
        ]
        
        for producto in productos_iniciales:
            cursor.execute('''
                INSERT OR IGNORE INTO productos 
                (codigo, nombre, descripcion, categoria, marca, modelo, precio_compra, precio_venta, 
                 precio, stock, stock_minimo, stock_maximo, proveedor, ubicacion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', producto)
        
        # Configuraciones iniciales ACTUALIZADA
        configuraciones_iniciales = [
            ('nombre_empresa', 'AutoCare Lubricentro', 'Nombre del negocio', 'texto'),
            ('telefono_empresa', '2222-2222', 'Teléfono principal', 'texto'),
            ('email_empresa', 'info@autocare.com', 'Email de contacto', 'texto'),
            ('direccion_empresa', 'San José, Costa Rica', 'Dirección física', 'texto'),
            ('moneda', 'CRC', 'Código de moneda', 'texto'),
            ('iva', '13', 'Porcentaje de IVA', 'numero'),
            ('recordatorio_cita_horas', '24', 'Horas antes para recordar citas', 'numero'),
            ('stock_minimo_alerta', '1', 'Activar alertas de stock mínimo', 'booleano'),
            ('puntos_por_compra', '10', 'Puntos de fidelidad por cada 10000 colones', 'numero'),
            ('mantenimiento_km', '5000', 'Kilometraje recomendado entre servicios', 'numero'),
            ('cambio_password_dias', '90', 'Días para forzar cambio de contraseña', 'numero'),
            ('notificaciones_email', '1', 'Enviar notificaciones por email', 'booleano'),
            ('notificaciones_sms', '0', 'Enviar notificaciones por SMS', 'booleano')
        ]
        
        for config in configuraciones_iniciales:
            cursor.execute('''
                INSERT OR IGNORE INTO configuracion (clave, valor, descripcion, tipo)
                VALUES (?, ?, ?, ?)
            ''', config)
        
        # Cliente demo ACTUALIZADO
        cursor.execute('''
            INSERT OR IGNORE INTO clientes (
                nombre, apellidos, cedula, telefono, email, direccion, 
                puntos_fidelidad, total_gastado
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', ('Juan Carlos', 'Rodríguez Pérez', '1-1234-5678', '8888-9999', 'juan.rodriguez@email.com', 'San José, Escazú, 200m sur del Mall', 750, 125000))
        
        # Vehículo demo
        cursor.execute('SELECT id FROM clientes WHERE cedula = ?', ('1-1234-5678',))
        cliente_id = cursor.fetchone()
        if cliente_id:
            cursor.execute('''
                INSERT OR IGNORE INTO vehiculos (cliente_id, marca, modelo, año, placa, color, kilometraje)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (cliente_id[0], 'Toyota', 'Corolla', 2020, 'ABC-123', 'Blanco', 45000))
        
        # Promociones demo
        promociones_iniciales = [
            ('Cambio de Aceite + Filtros', 'Cambio de aceite completo más cambio de todos los filtros del vehículo', 'porcentaje', 20, datetime.now().strftime('%Y-%m-%d'), '2024-12-31'),
            ('Mantenimiento Preventivo Premium', 'Servicio completo de mantenimiento con revisión de 30 puntos', 'porcentaje', 15, datetime.now().strftime('%Y-%m-%d'), '2024-11-30'),
            ('Primera Cita - Cliente Nuevo', 'Descuento especial para nuevos clientes en su primer servicio', 'porcentaje', 25, datetime.now().strftime('%Y-%m-%d'), '2024-12-31')
        ]
        
        for promo in promociones_iniciales:
            cursor.execute('''
                INSERT OR IGNORE INTO promociones (titulo, descripcion, tipo_descuento, valor_descuento, fecha_inicio, fecha_fin)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', promo)
        
        conn.commit()
    
    def hash_password(self, password):
        """Hashea una contraseña"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_user(self, username, password):
        """Verifica las credenciales de un usuario"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        hashed_password = self.hash_password(password)
        cursor.execute('''
            SELECT id, username, tipo, nombre FROM usuarios 
            WHERE username = ? AND password = ? AND activo = 1
        ''', (username, hashed_password))
        
        result = cursor.fetchone()
        
        # Si el usuario es válido, actualizar último acceso
        if result:
            cursor.execute('''
                UPDATE usuarios SET ultimo_acceso = ? WHERE id = ?
            ''', (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), result[0]))
            conn.commit()
            
            # Registrar el login
            self.log_activity(username, 'login', descripcion='Inicio de sesión exitoso')
            
            conn.close()
            return {'id': result[0], 'username': result[1], 'tipo': result[2], 'nombre': result[3]}
        
        conn.close()
        return None
    
    # ===== NUEVOS MÉTODOS HELPER =====
    
    def get_config(self, clave):
        """Obtiene un valor de configuración"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT valor FROM configuracion WHERE clave = ?', (clave,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    
    def set_config(self, clave, valor):
        """Establece un valor de configuración"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE configuracion SET valor = ?, fecha_actualizacion = CURRENT_TIMESTAMP 
            WHERE clave = ?
        ''', (valor, clave))
        conn.commit()
        conn.close()
    
    def log_activity(self, usuario, accion, tabla=None, registro_id=None, descripcion=None):
        """Registra una actividad en el log"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO log_actividades (usuario, accion, tabla_afectada, registro_id, descripcion)
            VALUES (?, ?, ?, ?, ?)
        ''', (usuario, accion, tabla, registro_id, descripcion))
        conn.commit()
        conn.close()
    
    def crear_notificacion(self, tipo, titulo, mensaje, fecha_programada=None, cliente_id=None):
        """Crea una nueva notificación"""
        conn = self.get_connection()
        cursor = conn.cursor()
        if not fecha_programada:
            fecha_programada = datetime.now()
        cursor.execute('''
            INSERT INTO notificaciones (tipo, titulo, mensaje, fecha_programada, cliente_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (tipo, titulo, mensaje, fecha_programada, cliente_id))
        conn.commit()
        conn.close()
    
    def get_notificaciones_pendientes(self):
        """Obtiene las notificaciones pendientes"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM notificaciones 
            WHERE estado = 'pendiente' AND fecha_programada <= datetime('now')
            ORDER BY fecha_programada
        ''')
        notificaciones = cursor.fetchall()
        conn.close()
        return notificaciones

    # ===== MÉTODOS PARA GESTIÓN DE USUARIOS =====
    
    def obtener_usuarios_con_acceso(self):
        """Obtiene usuarios con información de último acceso"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, username, nombre, tipo, email, telefono, 
                       fecha_registro, ultimo_acceso, activo
                FROM usuarios
                ORDER BY ultimo_acceso DESC NULLS LAST
            ''')
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo usuarios: {e}")
            return []
        finally:
            conn.close()


    # ===== MÉTODOS PARA SERVICIOS Y CITAS =====

    def obtener_servicios_activos(self):
        """Obtiene servicios activos para el sistema de citas"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, nombre, descripcion, precio, duracion_estimada, categoria
                FROM servicios 
                WHERE activo = 1
                ORDER BY categoria, nombre
            ''')
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo servicios: {e}")
            return []
        finally:
            conn.close()

    def crear_cita(self, cliente_id, vehiculo_id, servicio_id, fecha_cita, observaciones=None):
        """Crea una nueva cita"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Obtener precio del servicio
            cursor.execute('SELECT precio FROM servicios WHERE id = ?', (servicio_id,))
            precio_servicio = cursor.fetchone()[0]
            
            cursor.execute('''
                INSERT INTO citas (cliente_id, vehiculo_id, servicio_id, fecha_cita, 
                                 observaciones, precio_servicio, estado)
                VALUES (?, ?, ?, ?, ?, ?, 'programada')
            ''', (cliente_id, vehiculo_id, servicio_id, fecha_cita, observaciones, precio_servicio))
            
            cita_id = cursor.lastrowid
            
            # Crear notificación de recordatorio
            fecha_recordatorio = datetime.strptime(fecha_cita, '%Y-%m-%d %H:%M:%S') - timedelta(hours=24)
            cursor.execute('''
                INSERT INTO notificaciones (tipo, titulo, mensaje, fecha_programada, cliente_id)
                VALUES ('cita', 'Recordatorio de Cita', 
                       'Tiene una cita programada para mañana', ?, ?)
            ''', (fecha_recordatorio.strftime('%Y-%m-%d %H:%M:%S'), cliente_id))
            
            conn.commit()
            return cita_id
        except Exception as e:
            conn.rollback()
            print(f"Error creando cita: {e}")
            return None
        finally:
            conn.close()

    def obtener_citas_programadas(self, fecha_inicio=None, fecha_fin=None):
        """Obtiene citas programadas en un rango de fechas"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            query = '''
                SELECT c.id, cl.nombre, cl.apellidos, s.nombre as servicio,
                       c.fecha_cita, c.estado, c.precio_servicio
                FROM citas c
                JOIN clientes cl ON c.cliente_id = cl.id
                JOIN servicios s ON c.servicio_id = s.id
                WHERE 1=1
            '''
            params = []
            
            if fecha_inicio:
                query += ' AND c.fecha_cita >= ?'
                params.append(fecha_inicio)
            if fecha_fin:
                query += ' AND c.fecha_cita <= ?'
                params.append(fecha_fin)
                
            query += ' ORDER BY c.fecha_cita'
            
            cursor.execute(query, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo citas: {e}")
            return []
        finally:
            conn.close()

    def actualizar_base_datos(self):
        """Método público para actualizar la base de datos"""
        if not os.path.exists(self.db_name):
            print("❌ No se encontró el archivo de base de datos")
      
            return
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        print("🔄 Actualizando base de datos...")
        
        try:
            self.update_existing_tables(cursor, conn)
        finally:
            conn.close()


if __name__ == "__main__":
    db = DatabaseManager()
    db.initialize_database()
    print("Base de datos inicializada desde database.py")
