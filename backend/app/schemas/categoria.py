from pydantic import BaseModel, ConfigDict, Field, field_validator

class CategoriaBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=100)

class CategoriaCreate(CategoriaBase):
    """Lo que react envia al crear"""

class CategoriaUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    nombre: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator("nombre")  #Rechaza valor null
    @classmethod
    def rechazar_nulo(cls, valor):
        if valor is None:
            raise ValueError("Nombre no puede ser nulo")
        return valor

class CategoriaOut(CategoriaBase):

    model_config = ConfigDict(from_attributes=True)

    id_cat: int
