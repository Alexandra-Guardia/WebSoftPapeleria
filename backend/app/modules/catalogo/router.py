from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.modules.catalogo import service
from app.modules.catalogo.schemas import CategoriaCreate, CategoriaOut, ProductoCreate, ProductoUpdate, ProductoOut

from app.db.session import get_auth_db
from app.dependencies import UsuarioActual, get_current_user, get_db,requiere_privilegio

router = APIRouter(prefix="/api/catalogo", tags=["catalogo"], dependencies=[Depends(requiere_privilegio("productos"))])

escritura = [Depends(requiere_privilegio("productos"))]

#Categorias
@router.get("/categorias", response_model=list[CategoriaOut])
def listar_categorias(
    skip: int = Query(0, ge=0), 
    limit: int = Query(100, ge=1, le=100), 
    buscar: str | None = Query(None, max_length=100), 
    db: Session = Depends(get_db),):

    return service.listar_categorias(db, skip, limit, buscar)

@router.post("/categorias", response_model=CategoriaOut, status_code=status.HTTP_201_CREATED, dependencies=escritura)
def crear_categoria(data: CategoriaCreate, db: Session = Depends(get_db)):
    return service.crear_categoria(db, data)

#Productos
@router.get("/productos", response_model=list[ProductoOut])
def listar_productos(
    skip: int = Query(0, ge=0),
     limit: int = Query(50, ge=1, le=100),
    buscar: str | None = Query(None, max_length=100),
    id_cat: int | None = Query(None, gt=0),
    incluir_inactivos: bool = False,
    db: Session = Depends(get_db),
    usuario: UsuarioActual = Depends(get_current_user),):

    if incluir_inactivos and usuario.rol != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver productos inactivos",
        )
    return service.obtener_productos(db, skip, limit, buscar, id_cat, incluir_inactivos)

@router.post("/productos", response_model=ProductoOut, status_code=status.HTTP_201_CREATED, dependencies=escritura,)
def crear_producto(data: ProductoCreate, db: Session = Depends(get_db)):
    return service.crear_producto(db, data)

@router.patch("/productos/{producto_id}", response_model=ProductoOut, dependencies=escritura,)
def actualizar_producto(data: ProductoUpdate, producto_id: int = Path(..., gt=0), db: Session = Depends(get_db),):
    return service.actualizar_producto(db, producto_id, data)

@router.patch("/productos/{producto_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=escritura,)
def eliminar_producto(producto_id: int = Path(..., gt=0), db: Session = Depends(get_db)):
    service.eliminar_producto(db, producto_id)