from decimal import Decimal
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field

INT_MAX = 2147483647

IdProducto = Annotated[int, Field(gt=0, le=INT_MAX)]
Cantidad = Annotated[int, Field(gt=0, le=1000000)]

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
