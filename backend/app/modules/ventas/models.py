from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.catalogo.models import Producto
    from app.modules.usuarios.models import Usuario


class Venta(Base):
    __tablename__ = "tbl_venta"

    id_venta: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True)
    fecha: Mapped[datetime | None] = mapped_column(server_default=func.now())
    total: Mapped[Decimal] = mapped_column(Numeric(10,2), server_default="0")
    id_usuario: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tbl_usuarios.id_usuario"))

    usuario: Mapped[Optional["Usuario"]] = relationship(back_populates="ventas")
    detalles: Mapped[list["DetalleVenta"]] = relationship(back_populates="venta")


class DetalleVenta(Base):
    __tablename__ = "tbl_detalle_venta"

    id_det_ven: Mapped[int] = mapped_column(primary_key=True)
    cantidad: Mapped[int]
    precio_u: Mapped[Decimal] = mapped_column(Numeric(10,2))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10,2))
    id_venta: Mapped[int | None] = mapped_column(ForeignKey("tbl_venta.id_venta"))
    id_producto: Mapped[int | None] = mapped_column(ForeignKey("tbl_producto.id_producto"))

    venta: Mapped[Optional["Venta"]] = relationship(back_populates="detalles")
    producto: Mapped[Optional["Producto"]] = relationship(back_populates="detalles_venta")