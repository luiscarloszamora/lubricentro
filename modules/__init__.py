# modules/__init__.py
from .productos import ProductosManager
from .clientes import ClientesManager
from .ventas import VentasManager
from .servicios import ServiciosManager
from .agenda import AgendaManager
from .reportes import ReportesManager
from .almacenes import AlmacenesManager
from .provedores import ProvedoresManager


__all__ = [
    'VentasManager',
    'ProductosManager', 
    'ServiciosManager',
    'ClientesManager',
    'AgendaManager',
    'ReportesManager',
    'AlmacenesManager',
    'ProvedoresManager'
]   