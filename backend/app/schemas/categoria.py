from pydantic import BaseModel, ConfigDict, Field, field_validator

class CategoriaBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=100)

class CategoriaCreate(CategoriaBase):
    pass


class CategoriaOut(CategoriaBase):

    model_config = ConfigDict(from_attributes=True)

    id_cat: int
