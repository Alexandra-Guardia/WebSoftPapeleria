from fastapi import APIRouter, Depends, HTTPException, Path, status, Request
from sqlalchemy.orm import Session

from app.dependencies import UsuarioActual, get_db, requiere_administrador
from app.modules.usuarios import service
from app.modules.usuarios.schemas import UsuarioCreate, UsuarioOut, UsuarioUpdate

router = APIRouter(prefix="/api/usuarios",tags=["usuarios"],dependencies=[Depends(requiere_administrador)])

NO_ENCONTRADO = HTTPException(status.HTTP_404_NOT_FOUND, "Usuario no encontrado")
TELEFONO_REPETIDO = HTTPException(status.HTTP_409_CONFLICT, "Ese teléfono ya está registrado")


@router.get("", response_model=list[UsuarioOut])
def listar_usuarios(db: Session = Depends(get_db)):
    return service.listar(db)


@router.get("/{id_usuario}", response_model=UsuarioOut)
def obtener_usuario(id_usuario: int = Path(gt=0), db: Session = Depends(get_db)):
    try:
        return service.obtener(db, id_usuario)
    except service.UsuarioNoEncontrado:
        raise NO_ENCONTRADO


@router.post("", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
def crear_usuario(
    datos: UsuarioCreate,
    request: Request,
    actual: UsuarioActual = Depends(requiere_administrador),
    db: Session = Depends(get_db),
):
    ip = request.client.host if request.client else None
    try:
        return service.crear(db, datos, actual.id_usuario, ip)
    except service.TelefonoDuplicado:
        raise TELEFONO_REPETIDO


@router.patch("/{id_usuario}", response_model=UsuarioOut)
def actualizar_usuario(
    datos: UsuarioUpdate,
    request: Request,
    id_usuario: int = Path(gt=0),
    actual: UsuarioActual = Depends(requiere_administrador),
    db: Session = Depends(get_db),
):
    ip = request.client.host if request.client else None
    try:
        return service.actualizar(db, id_usuario, datos, actual.id_usuario, ip)
    except service.UsuarioNoEncontrado:
        raise NO_ENCONTRADO
    except service.TelefonoDuplicado:
        raise TELEFONO_REPETIDO
    except service.CambioPropioNoPermitido:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "No puedes desactivarte ni quitarte el rol de administrador",
        )