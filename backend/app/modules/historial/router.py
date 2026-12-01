from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db, requiere_administrador
from app.modules.historial import service
from app.modules.historial.schemas import HistorialFiltros, HistorialPage

router = APIRouter(
    prefix="/api/historial",
    tags=["historial"],
    dependencies=[Depends(requiere_administrador)],  # contiene IPs y datos de todos
)


@router.get("", response_model=HistorialPage)
def listar_historial(
    filtros: Annotated[HistorialFiltros, Query()],
    db: Session = Depends(get_db),
):
    return service.listar(db, filtros)