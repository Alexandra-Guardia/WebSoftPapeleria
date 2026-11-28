from sqlalchemy import BigInteger, Enum, String
from sqlalchemy.dialects.mysql import SET
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base

class Usuario(Base):
    __tablename__ = "tbl_usuarios"

    id_usuario: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    telefono: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(100))
    pass_hash: Mapped[str] = mapped_column(String(255))
    estado: Mapped[str] = mapped_column(String(20), server_default="activo")
    sesion: Mapped[str] = mapped_column(String(100))
    rol: Mapped[str] = mapped_column(Enum("administrador", "vendedor"))
    privilegios: Mapped[set[str]] = mapped_column(SET("productos", "ventas", "reportes", "entrada_gastos"), server_default="",)