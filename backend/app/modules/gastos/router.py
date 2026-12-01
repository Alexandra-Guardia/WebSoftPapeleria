from fastapi import APIRouter, Depends, Query, status, Request
from typing import Annotated
from sqlalchemy.orm import Session


from app.modules.gastos import service
from app.modules.gastos.schemas import GastoCreate, GastoFiltros, GastoOut, GastoPage
from app.dependencies import get_current_user, get_db, requiere_privilegio


router = APIRouter(prefix="/api/gastos", tags=["gastos"])

escritura = [Depends(requiere_privilegio("entradas_gastos"))]

@router.get("", response_model=GastoPage)
def listar_gastos(
    filtros: Annotated[GastoFiltros, Query()],
    db: Session = Depends(get_db),
):
    return service.listar_gastos(db, filtros)


@router.get("/{id_gasto}", response_model=GastoOut)
def obtener_gasto(id_gasto: int, db: Session = Depends(get_db)):
    return service.obtener_gasto(db, id_gasto)

@router.post("", response_model=GastoOut, status_code=status.HTTP_201_CREATED, dependencies=escritura)
def crear_gasto(
    datos: GastoCreate,
    request: Request,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    ip = request.client.host if request.client else None
    return service.crear(db, datos, usuario.id_usuario, ip)
