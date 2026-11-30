from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

#Formatos:
Estado = Literal["activo", "inactivo"]
Rol = Literal["administrador", "vendedor"]
Privilegio = Literal["productos", "ventas", "reportes", "entrada_gastos"]

Telefono = Annotated[str, Field(pattern=r"^9[0-9]{9}$")]
Nombre = Annotated[str, Field(min_length=1, max_length=100)]
Privilegios = Annotated[set[Privilegio], Field(min_length=1)]
Password = Annotated[
    str,
    Field(pattern=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,16}$"),
]


class UsuarioBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    telefono: Telefono
    nombre: Nombre
    estado: Estado = "activo"
    rol: Rol
    privilegios: Privilegios


class UsuarioCreate(UsuarioBase):
    #Los patrones con (?=...) necesitan el motor de Python
    model_config = ConfigDict(regex_engine="python-re")

    password: Password


class UsuarioUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    telefono: Telefono | None = None
    password: Password | None = None
    sesion: str | None = None
    nombre: Nombre | None = None
    estado: Estado | None = None
    rol: Rol | None = None
    privilegios: Privilegios | None = None


    @field_validator("telefono", "nombre", "estado", "rol", "privilegios", "password", "sesion")
    @classmethod
    def rechazar_nulo(cls, valor):
        if valor is None:
            raise ValueError("Este campo no puede ser nulo")
        return valor

    @model_validator(mode="after")
    def al_menos_un_campo(self):
        if not self.model_fields_set:
            raise ValueError("Debes enviar al menos un campo a actualizar")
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


class UsuarioOut(BaseModel):  
    model_config = ConfigDict(from_attributes=True)

    id_usuario: int
    telefono: str
    nombre: str
    estado: str
    rol: str
    privilegios: set[str]