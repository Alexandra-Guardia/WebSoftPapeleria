from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.usuarios.models import Usuario

class Historial(Base):
    __tablename__ = "tbl_historial"

    id_his: Mapped[int] = mapped_column(primary_key=True)
    tabla: Mapped[str] = mapped_column(String(50))
    id_registro: Mapped[int]
    accion: Mapped[str] = mapped_column(String(20))
    datos_anteriores: Mapped[str | None] = mapped_column(Text)
    datos_nuevos: Mapped[str | None] = mapped_column(Text)
    fecha: Mapped[datetime | None] = mapped_column(server_default=func.now())
    ip: Mapped[str | None] = mapped_column(String(45))
    id_usuario: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tbl_usuarios.id_usuario"))

    usuario: Mapped[Optional["Usuario"]] = relationship(back_populates="historial")