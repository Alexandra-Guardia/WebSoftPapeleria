from datetime import datetime
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base

class ControlLogin(Base):
    __tablename__ = "tbl_control_login"

    telefono: Mapped[str] = mapped_column(String(20), primary_key=True)
    ip: Mapped[str] = mapped_column(String(45), primary_key=True)
    intentos: Mapped[int] = mapped_column(server_default="0")
    ultimo_fallo: Mapped[datetime | None]
    bloqueado_hasta: Mapped[datetime | None]