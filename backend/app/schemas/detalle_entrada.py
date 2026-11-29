from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

INT_MAX = 2147483647
#Formatos
Cantidad = Annotated[int, Field(gt=0, le=INT_MAX)]
CostoU = Annotated[Decimal, Field(gt = 0, max_digits=10, decimal_places=2)]
IdGasto = Annotated[int, Field(gt=0, le=INT_MAX)]
IdProducto = Annotated[int, Field(gt=0, le=INT_MAX)]

class DetalleEntradaBase(BaseModel):
    cantidad: Cantidad
    costo_u: CostoU
    id_producto: IdProducto

class DetalleEntradaCreate(DetalleEntradaBase):
    id_gasto: IdGasto

class DetalleEntradaUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cantidad: Cantidad | None = None
    costo_u: CostoU | None = None
    id_producto: IdProducto | None = None

    @field_validator("cantidad", "costo_u", "id_producto")
    @classmethod
    def rechazar_nulo(cls, valor):
        if valor is None:
            raise ValueError("Este campo no puede ser nulo")
        return valor

    @model_validator(mode="after")
    def al_menos_un_campo(self):
        if not self.model_fields_set:
            raise ValueError("Debes enviar al menos un campo a actualizar")
        return self

class DetalleEntradaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_det_ent: int
    cantidad: int
    costo_u: Decimal
    id_gasto: int | None
    id_producto: int |None