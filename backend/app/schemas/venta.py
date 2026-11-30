from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from app.schemas.detalle_venta import DetalleVentaCreate, DetalleVentaOut

class VentaCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    detalles: list[DetalleVentaCreate] = Field(min_length=1, max_length=100)

    @field_validator("detalles")
    @classmethod
    def sin_productos_repetidos(cls, detalles):
        ids = [detalle.id_producto for detalle in detalles]
        if len(ids) != len(set(ids)):
            raise ValueError("No puede haber productos repetidos en la venta")
        return detalles

class VentaFiltros(BaseModel):  # query params del listado
    model_config = ConfigDict(extra="forbid")

    desde: date | None = None
    hasta: date | None = None
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def rango_valido(self):
        if self.desde and self.hasta and self.desde > self.hasta:
            raise ValueError("'desde' no puede ser posterior a 'hasta'")
        return self

class VentaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_venta: int
    codigo: str
    fecha: datetime | None
    total: Decimal
    id_usuario: int | None
    detalles: list[DetalleVentaOut]
