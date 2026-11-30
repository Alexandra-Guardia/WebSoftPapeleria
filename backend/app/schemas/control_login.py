from datetime import datetime
from pydantic import BaseModel, ConfigDict

class ControlLoginOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    telefono: str
    ip: str
    intentos: int
    ultimo_fallo: datetime | None
    bloqueado_hasta: datetime | None