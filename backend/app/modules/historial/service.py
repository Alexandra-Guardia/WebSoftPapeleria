import json
from datetime import datetime, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.historial.models import Historial
from app.modules.historial.schemas import HistorialCreate, HistorialFiltros

INSERTAR = "insertar"
ACTUALIZAR = "actualizar"

# Nunca se guardan en el historial
CAMPOS_SECRETOS = {"password", "pass_hash", "sesion"}


def _convertir(valor: object) -> object:
    return sorted(valor) if isinstance(valor, set) else str(valor)


def _a_texto(datos: dict | None) -> str | None:
    if datos is None:
        return None
    visibles = {k: v for k, v in datos.items() if k not in CAMPOS_SECRETOS}
    return json.dumps(visibles, ensure_ascii=False, default=_convertir)


def registrar(
    db: Session,
    *,
    tabla: str,
    id_registro: int,
    accion: str,
    id_usuario: int,
    ip: str | None,
    antes: dict | None = None,
    despues: dict | None = None,
) -> None:
    """Sin commit: lo confirma quien hace el cambio, en la misma transacción."""
    registro = HistorialCreate(
        tabla=tabla,
        id_registro=id_registro,
        accion=accion,
        ip=ip,
        datos_anteriores=_a_texto(antes),
        datos_nuevos=_a_texto(despues),
    )
    db.add(Historial(**registro.model_dump(), id_usuario=id_usuario))


def listar(db: Session, filtros: HistorialFiltros) -> dict:
    consulta = select(Historial)
    for campo in ("tabla", "accion", "id_usuario"):
        valor = getattr(filtros, campo)
        if valor is not None:
            consulta = consulta.where(getattr(Historial, campo) == valor)
    if filtros.desde:
        consulta = consulta.where(Historial.fecha >= datetime.combine(filtros.desde, time.min))
    if filtros.hasta:
        # Incluye todo el día final
        consulta = consulta.where(Historial.fecha <= datetime.combine(filtros.hasta, time.max))

    total = db.scalar(select(func.count()).select_from(consulta.subquery()))
    items = db.scalars(
        consulta.order_by(Historial.fecha.desc(), Historial.id_his.desc())
        .limit(filtros.limit)
        .offset(filtros.offset)
    ).all()
    return {"total": total, "limit": filtros.limit, "offset": filtros.offset, "items": items}