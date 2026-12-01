from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

INT_MAX = 2147483647

# Formatos:
Tabla = Annotated[str, Field(min_length=1, max_length=50)]
Accion = Annotated[str, Field(min_length=1, max_length=20)]
Ip = Annotated[str, Field(max_length=45)]
IdRegistro = Annotated[int, Field(gt=0, le=INT_MAX)]
IdUsuario = Annotated[int, Field(gt=0)]


class HistorialCreate(BaseModel):  # uso interno, no exponer como endpoint
    model_config = ConfigDict(str_strip_whitespace=True)

    tabla: Tabla
    id_registro: IdRegistro
    accion: Accion
    datos_anteriores: str | None = None
    datos_nuevos: str | None = None
    ip: Ip | None = None


class HistorialFiltros(BaseModel):  # query params del listado
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    tabla: Tabla | None = None
    accion: Accion | None = None
    id_usuario: IdUsuario | None = None
    desde: date | None = None
    hasta: date | None = None
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def rango_valido(self):
        if self.desde and self.hasta and self.desde > self.hasta:
            raise ValueError("'desde' no puede ser posterior a 'hasta'")
        return self


class HistorialOut(BaseModel):  #Response
    model_config = ConfigDict(from_attributes=True)

    id_his: int
    tabla: str
    id_registro: int
    accion: str
    datos_anteriores: str | None
    datos_nuevos: str | None
    fecha: datetime | None
    ip: str | None
    id_usuario: int | None


class HistorialPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[HistorialOut]