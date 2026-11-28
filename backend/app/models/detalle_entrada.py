from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base

if TYPE_CHECKING:
    from app.models.gasto import Gasto
    from app.models.producto import Producto

class DetalleEntrada(Base):
    __tablename__ = "tbl_detalle_entrada"

    id_det_ent: Mapped[int] = mapped_column(primary_key=True)
    cantidad: Mapped[int]
    costo_u: Mapped[Decimal] = mapped_column(Numeric(10,2))
    id_gasto: Mapped[int | None] = mapped_column(ForeignKey("tbl_gasto.id_gasto"))
    id_producto: Mapped[int | None] = mapped_column(ForeignKey("tbl_producto.id_producto"))

    gasto: Mapped[Optional["Gasto"]] = relationship(back_populates="detalles")
    producto: Mapped[Optional["Producto"]] = relationship(back_populates="detalles_Entrada") 