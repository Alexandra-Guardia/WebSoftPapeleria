from datetime import datetime, time, timedelta
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.modules.catalogo.models import Producto
from app.modules.gastos.models import DetalleEntrada, Gasto
from app.modules.gastos.schemas import GastoCreate, GastoEntradaCreate, GastoFiltros
from app.modules.historial import service as historial

PREFIJOS = {"gasto": "GAS", "entrada": "ENT"}


def _aplicar_filtros(stmt, f: GastoFiltros):
    if f.tipo:
        stmt = stmt.where(Gasto.tipo == f.tipo)
    if f.desde:
        stmt = stmt.where(Gasto.fecha >= datetime.combine(f.desde, time.min))
    if f.hasta:
        #'hasta' inclusivo: todo el día, no solo hasta las 00:00
        fin = datetime.combine(f.hasta + timedelta(days=1), time.min)
        stmt = stmt.where(Gasto.fecha < fin)
    return stmt


def listar_gastos(db: Session, f: GastoFiltros) -> dict:
    base = _aplicar_filtros(select(Gasto), f)
    total = db.scalar(select(func.count()).select_from(base.subquery()))
    items = db.scalars(
        base.options(selectinload(Gasto.detalles))
        .order_by(Gasto.fecha.desc(), Gasto.id_gasto.desc())
        .limit(f.limit)
        .offset(f.offset)
    ).all()
    return {"total": total, "limit": f.limit, "offset": f.offset, "items": items}


def obtener_gasto(db: Session, id_gasto: int) -> Gasto:
    gasto = db.scalar(
        select(Gasto)
        .options(selectinload(Gasto.detalles))
        .where(Gasto.id_gasto == id_gasto)
    )
    if not gasto:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Gasto no encontrado")
    return gasto


def _cargar_productos(db: Session, datos: GastoEntradaCreate) -> dict[int, Producto]:
    """Bloquea las filas (ordenadas por id para evitar deadlocks) y valida."""
    ids = sorted({d.id_producto for d in datos.detalles})
    productos = db.scalars(
        select(Producto)
        .where(Producto.id_producto.in_(ids))
        .order_by(Producto.id_producto)
        .with_for_update()
    ).all()
    por_id = {p.id_producto: p for p in productos}

    faltantes = [i for i in ids if i not in por_id]
    if faltantes:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            f"Productos inexistentes: {faltantes}",
        )

    inactivos = [p.id_producto for p in productos if p.estado != "activo"]
    if inactivos:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            f"Productos inactivos: {inactivos}",
        )
    return por_id


def crear(db: Session, datos: GastoCreate, id_usuario: int, ip: str | None = None) -> Gasto:
    #codigo es NOT NULL y unique: temporal (20 chars) y se reemplaza al tener el id
    gasto = Gasto(
        codigo=f"TMP-{uuid4().hex[:16]}",
        tipo=datos.tipo,
        concepto=datos.concepto,
        id_usuario=id_usuario,
    )

    try:
        if isinstance(datos, GastoEntradaCreate):
            productos = _cargar_productos(db, datos)
            gasto.monto = datos.total  #calculado en servidor
            gasto.detalles = [
                DetalleEntrada(
                    cantidad=d.cantidad,
                    costo_u=d.costo_u,
                    id_producto=d.id_producto,
                )
                for d in datos.detalles
            ]
            for d in datos.detalles:
                productos[d.id_producto].stock += d.cantidad
        else:
            gasto.monto = datos.monto

        db.add(gasto)
        db.flush()  #genera id_gasto
        gasto.codigo = f"{PREFIJOS[datos.tipo]}-{gasto.id_gasto:06d}"
        
        historial.registrar(
            db,
            tabla=Gasto.__tablename__,
            id_registro=gasto.id_gasto,
            accion=historial.INSERTAR,
            id_usuario=id_usuario,
            ip=ip,
            despues={
                **datos.model_dump(),
                "codigo": gasto.codigo,
                "monto": gasto.monto,  # en una entrada lo calcula el servidor
            },
        )
        db.commit()
    except Exception:
        db.rollback()  
        raise

    return obtener_gasto(db, gasto.id_gasto)  