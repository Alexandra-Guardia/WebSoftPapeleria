from typing import TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base

if TYPE_CHECKING:
    from app.models.producto import Producto

class Categoria(Base):
    __tablename__ = "tbl_categorias"

    id_cat: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))

    productos: Mapped[list["Producto"]] = relationship(back_populates="categoria")