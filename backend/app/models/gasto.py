from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped,  mapped_column, relationship

from app.db.database import Base

if TYPE_CHECKING:
    from app.models.usuario import Usuario
    from app.models.detalle_entrada import DetalleEntrada

class Gasto(Base):
    __tablename__ = "tbl_gasto"

    id_gasto: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True)
    tipo: Mapped[str | None] = mapped_column(String(50))
    concepto: Mapped[str | None] = mapped_column(String(200))
    monto: Mapped[Decimal] = mapped_column(Numeric(10,2))
    fecha: Mapped[datetime | None] = mapped_column(server_default=func.now())
    id_usuario: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tbl_usuarios.id_usuario"))

    usuario: Mapped[Optional["Usuario"]] = relationship(back_populates="gastos")
    detalles: Mapped[list["DetalleEntrada"]] = relationship(back_populates="gasto")

