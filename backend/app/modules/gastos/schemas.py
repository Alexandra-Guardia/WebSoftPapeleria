from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

INT_MAX = 2147483647
MONTO_MAX = Decimal("99999999.99")

# Formatos
Cantidad = Annotated[int, Field(gt=0, le=INT_MAX)]
CostoU = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]
IdProducto = Annotated[int, Field(gt=0, le=INT_MAX)]
Concepto = Annotated[str, Field(min_length=1, max_length=200)]
Monto = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]
TipoFiltro = Literal["gasto", "entrada"]


#Detalle Entrada

class DetalleEntradaBase(BaseModel):
    cantidad: Cantidad
    costo_u: CostoU
    id_producto: IdProducto


class DetalleEntradaCreate(DetalleEntradaBase):
    model_config = ConfigDict(extra="forbid")


class DetalleEntradaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_det_ent: int
    cantidad: int
    costo_u: Decimal
    id_gasto: int | None
    id_producto: int | None


#Gasto

class GastoGeneralCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    tipo: Literal["gasto"]
    concepto: Concepto
    monto: Monto


class GastoEntradaCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    tipo: Literal["entrada"]
    concepto: Concepto
    detalles: Annotated[list[DetalleEntradaCreate], Field(min_length=1, max_length=100)]

    @field_validator("detalles")
    @classmethod
    def sin_productos_repetidos(cls, detalles):
        ids = [d.id_producto for d in detalles]
        if len(ids) != len(set(ids)):
            raise ValueError("No puede haber productos repetidos en el gasto")
        return detalles

    @property
    def total(self) -> Decimal:
        return sum((d.cantidad * d.costo_u for d in self.detalles), Decimal("0"))

    @model_validator(mode="after")
    def total_en_rango(self):
        if self.total > MONTO_MAX:
            raise ValueError("El total de la entrada excede el monto máximo permitido")
        return self


GastoCreate = Annotated[
    GastoGeneralCreate | GastoEntradaCreate, Field(discriminator="tipo")
]


class GastoFiltros(BaseModel):  #query params del listado
    model_config = ConfigDict(extra="forbid")

    tipo: TipoFiltro | None = None
    desde: date | None = None
    hasta: date | None = None
    limit: int = Field(default=10, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def rango_valido(self):
        if self.desde and self.hasta and self.desde > self.hasta:
            raise ValueError("'desde' no puede ser posterior a 'hasta'")
        return self


class GastoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_gasto: int
    codigo: str
    fecha: datetime | None
    tipo: str | None
    concepto: str | None
    monto: Decimal
    id_usuario: int | None

    detalles: list[DetalleEntradaOut]

class GastoPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[GastoOut]