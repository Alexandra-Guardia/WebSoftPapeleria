from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

INT_MAX = 2147483647

# Formatos
IdProducto = Annotated[int, Field(gt=0, le=INT_MAX)]
Cantidad = Annotated[int, Field(gt=0, le=1000000)]


#Detalle Venta

class DetalleVentaBase(BaseModel):
    id_producto: IdProducto
    cantidad: Cantidad


class DetalleVentaCreate(DetalleVentaBase):
    model_config = ConfigDict(extra="forbid")


class DetalleVentaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_det_ven: int
    cantidad: int
    precio_u: Decimal
    subtotal: Decimal
    id_venta: int | None
    id_producto: int | None


#Venta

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