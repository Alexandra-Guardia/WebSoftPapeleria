from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base

if TYPE_CHECKING:
    from app.models.producto import Producto
    from app.models.venta import Venta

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