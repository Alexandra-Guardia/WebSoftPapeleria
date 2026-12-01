from app.modules.catalogo.models import Producto, Categoria
from app.modules.catalogo.schemas import ProductoCreate, ProductoUpdate, CategoriaCreate
from app.modules.historial import service as historial
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

ACTIVO = "activo"


#Listar la categoria
def listar_categorias(db: Session, skip: int = 0, limit: int = 100, buscar: str | None = None) -> list[Categoria]:
    query = db.query(Categoria)
    if buscar:
        query = query.filter(Categoria.nombre.ilike(f"%{buscar.strip()}%"))
    return query.order_by(Categoria.nombre).offset(skip).limit(limit).all()

def crear_categoria(db: Session, data: CategoriaCreate, id_usuario: int, ip: str | None = None) -> Categoria:
    existe = (db.query(Categoria.id_cat).filter(func.lower(Categoria.nombre) == data.nombre.lower()).first())
    if existe:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una categoria con ese nombre",
        )

    categoria = Categoria(**data.model_dump())
    db.add(categoria)

    try:
        db.flush()  # asigna id_cat
        historial.registrar(
            db,
            tabla=Categoria.__tablename__,
            id_registro=categoria.id_cat,
            accion=historial.INSERTAR,
            id_usuario=id_usuario,
            ip=ip,
            despues=data.model_dump(),
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo crear la categoria",
        )

    db.refresh(categoria)
    return categoria

def obtener_productos(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    buscar: str | None = None,
    id_cat: int | None = None,
    incluir_inactivos: bool = False,
) -> list[Producto]:
    query = db.query(Producto)

    if not incluir_inactivos:
        query = query.filter(Producto.estado == ACTIVO)
    if id_cat is not None:
        query = query.filter(Producto.id_cat == id_cat)
    if buscar:
        patron = f"%{buscar.strip()}%"
        query = query.filter(
            or_(Producto.nombre.ilike(patron), Producto.codigo.ilike(patron))
        )

    return query.order_by(Producto.nombre).offset(skip).limit(limit).all()

#Obtener producto
def obtener_producto(db: Session, busqueda: str, incluir_inactivos: bool = False) -> Producto:
    busqueda = busqueda.strip()
    if not busqueda:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debes indicar un nombre o código")

    query = db.query(Producto).filter(or_(Producto.nombre == busqueda, Producto.codigo == busqueda))

    if not incluir_inactivos:
        query = query.filter(Producto.estado == ACTIVO)

    producto = query.order_by((Producto.codigo == busqueda).desc()).first()

    if producto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado"
        )
    return producto


#Crear producto
def crear_producto(db: Session, data: ProductoCreate, id_usuario: int, ip: str | None = None) -> Producto:
    existente = (db.query(Producto).filter(or_(Producto.codigo == data.codigo, Producto.nombre == data.nombre)).first())
    
    if existente:
        campo = "código" if existente.codigo == data.codigo else "nombre"
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un producto con ese {campo}",
        )

    if data.id_cat is not None and db.get(Categoria, data.id_cat) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La categoría indicada no existe",
        )

    producto = Producto(**data.model_dump())
    db.add(producto)
    try:
        db.flush()  # asigna id_producto; un duplicado puede fallar aquí
        historial.registrar(
            db,
            tabla=Producto.__tablename__,
            id_registro=producto.id_producto,
            accion=historial.INSERTAR,
            id_usuario=id_usuario,
            ip=ip,
            despues=data.model_dump(),
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo crear el producto: dato duplicado o inválido",
        )
    db.refresh(producto)
    return producto


#Actualizar
def actualizar_producto(
    db: Session,
    producto_id: int,
    data: ProductoUpdate,
    id_usuario: int,
    ip: str | None = None,
) -> Producto:
    producto = db.get(Producto, producto_id)  # sin filtrar estado: permite reactivar
    if producto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )

    cambios = data.model_dump(exclude_unset=True)

    if cambios.get("id_cat") is not None and db.get(Categoria, cambios["id_cat"]) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La categoría indicada no existe",
        )

    antes = {campo: getattr(producto, campo) for campo in cambios}

    for campo, valor in cambios.items():
        setattr(producto, campo, valor)

    historial.registrar(
        db,
        tabla=Producto.__tablename__,
        id_registro=producto_id,
        accion=historial.ACTUALIZAR,
        id_usuario=id_usuario,
        ip=ip,
        antes=antes,
        despues=cambios,
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo actualizar el producto",
        )
    db.refresh(producto)
    return producto

#Eliminar
def eliminar_producto(db: Session, producto_id: int, id_usuario: int, ip: str | None = None) -> None:
    producto = db.get(Producto, producto_id)

    if producto is None or producto.estado == "inactivo":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )

    antes = {"estado": producto.estado}
    producto.estado = "inactivo"
    historial.registrar(
        db,
        tabla=Producto.__tablename__,
        id_registro=producto_id,
        accion=historial.ACTUALIZAR,
        id_usuario=id_usuario,
        ip=ip,
        antes=antes,
        despues={"estado": "inactivo"},
    )
    db.commit()
