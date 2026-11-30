from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Enum, String
from sqlalchemy.dialects.mysql import SET
from sqlalchemy.ext.mutable import MutableSet
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.historial.models import Historial
    from app.modules.ventas.models import Venta
    from app.modules.gastos.models import Gasto

class Usuario(Base):
    __tablename__ = "tbl_usuarios"

    id_usuario: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    telefono: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(100))
    pass_hash: Mapped[str] = mapped_column(String(255))
    estado: Mapped[str] = mapped_column(Enum("activo", "inactivo"), server_default="activo")
    sesion: Mapped[str | None] = mapped_column(String(100))
    rol: Mapped[str] = mapped_column(Enum("administrador", "vendedor"))
    privilegios: Mapped[set[str]] = mapped_column(MutableSet.as_mutable(SET("productos", "ventas", "reportes", "entradas_gastos")), server_default="",)

    historial: Mapped[list["Historial"]] = relationship(back_populates="usuario")
    ventas: Mapped[list["Venta"]] = relationship(back_populates="usuario")
    gastos: Mapped[list["Gasto"]] = relationship(back_populates="usuario")