from datetime import datetime, time
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.catalogo.models import Producto
from app.modules.ventas.models import DetalleVenta, Venta
from app.modules.ventas.schemas import VentaCreate, VentaFiltros

TOTAL_MAX = Decimal("99999999.99")  # límite de Numeric(10,2)


class VentaNoEncontrada(Exception):
    pass


class VentaRechazada(Exception):
    """El mensaje explica el motivo y se puede mostrar al usuario."""


def listar(db: Session, filtros: VentaFiltros) -> list[Venta]:
    consulta = select(Venta).options(selectinload(Venta.detalles))
    if filtros.desde:
        consulta = consulta.where(Venta.fecha >= datetime.combine(filtros.desde, time.min))
    if filtros.hasta:
        # Incluye todo el día final
        consulta = consulta.where(Venta.fecha <= datetime.combine(filtros.hasta, time.max))
    consulta = (
        consulta.order_by(Venta.fecha.desc(), Venta.id_venta.desc())
        .limit(filtros.limit)
        .offset(filtros.offset)
    )
    return list(db.scalars(consulta))


def obtener(db: Session, id_venta: int) -> Venta:
    venta = db.get(Venta, id_venta, options=[selectinload(Venta.detalles)])
    if venta is None:
        raise VentaNoEncontrada()
    return venta


def crear(db: Session, datos: VentaCreate, id_usuario: int) -> Venta:
    try:
        venta = _armar_venta(db, datos, id_usuario)
        db.add(venta)
        db.flush()  # MySQL asigna id_venta, todavía sin confirmar
        venta.codigo = f"VEN-{venta.id_venta:016d}"
        db.flush()
        id_venta = venta.id_venta
        # shortcut: un interbloqueo de MySQL responde 500; reintentar si llega a ocurrir
        db.commit()
    except Exception:
        db.rollback()  # libera los bloqueos y no deja nada a medias
        raise
    return obtener(db, id_venta)


def _armar_venta(db: Session, datos: VentaCreate, id_usuario: int) -> Venta:
    ids = [detalle.id_producto for detalle in datos.detalles]

    # Bloquea las filas hasta el commit, siempre en el mismo orden
    consulta = (
        select(Producto)
        .where(Producto.id_producto.in_(ids))
        .order_by(Producto.id_producto)
        .with_for_update()
    )
    productos = {p.id_producto: p for p in db.scalars(consulta)}

    detalles = []
    total = Decimal("0")
    for linea in datos.detalles:
        producto = productos.get(linea.id_producto)
        if producto is None or producto.estado != "activo":
            raise VentaRechazada(f"El producto {linea.id_producto} no está disponible")
        if producto.stock < linea.cantidad:
            raise VentaRechazada(
                f"Stock insuficiente de {producto.nombre}: quedan {producto.stock}"
            )

        subtotal = producto.precio * linea.cantidad
        total += subtotal
        producto.stock -= linea.cantidad
        detalles.append(
            DetalleVenta(
                id_producto=producto.id_producto,
                cantidad=linea.cantidad,
                precio_u=producto.precio,
                subtotal=subtotal,
            )
        )

    if total > TOTAL_MAX:
        raise VentaRechazada("El total supera el máximo permitido")

    return Venta(
        codigo=uuid4().hex[:20],  # provisional y único; se reemplaza al tener el ID
        total=total,
        id_usuario=id_usuario,
        detalles=detalles,
    )