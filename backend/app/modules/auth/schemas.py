from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.usuarios.schemas import Telefono


class LoginIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    telefono: Telefono
    #repr=False evita que aparezca al imprimir el objeto
    password: str = Field(min_length=1, max_length=128, repr=False)


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class ControlLoginOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    telefono: str
    ip: str
    intentos: int
    ultimo_fallo: datetime | None
    bloqueado_hasta: datetime | None