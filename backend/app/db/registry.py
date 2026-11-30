from app.modules.auth.models import ControlLogin
from app.modules.catalogo.models import Categoria, Producto
from app.modules.gastos.models import DetalleEntrada, Gasto
from app.modules.historial.models import Historial
from app.modules.usuarios.models import Usuario
from app.modules.ventas.models import DetalleVenta, Venta


__all__ = ["Categoria","Producto","Usuario","Historial","Venta","Gasto","DetalleVenta","DetalleEntrada"]