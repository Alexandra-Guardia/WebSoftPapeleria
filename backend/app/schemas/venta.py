from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.schemas.detalle_venta import DetalleVentaCreate, DetalleVentaOut

class VentaCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    detalles: list[DetalleVentaCreate] = Field(min_length=1)

    @field_validator("detalles")
    @classmethod
    def sin_productos_repetidos(cls, detalles):
        ids = [detalle.id_producto for detalle in detalles]
        if len(ids) != len(set(ids)):
            raise ValueError("No puede haber productos repetidos en la venta")
        return detalles

class VentaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_venta: int
    codigo: str
    fecha: datetime | None
    total: Decimal
    id_usuario: int | None
    detalles: list[DetalleVentaOut]
