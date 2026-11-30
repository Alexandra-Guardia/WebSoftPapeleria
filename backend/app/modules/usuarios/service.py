from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hashear_password
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.schemas import UsuarioCreate, UsuarioUpdate

# Código de MySQL para un valor duplicado en una clave única
ER_DUP_ENTRY = 1062


class UsuarioNoEncontrado(Exception):
    pass


class TelefonoDuplicado(Exception):
    pass


class CambioPropioNoPermitido(Exception):
    pass


def _guardar(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if error.orig.args[0] == ER_DUP_ENTRY:
            raise TelefonoDuplicado() from error
        raise


def listar(db: Session) -> list[Usuario]:
    # shortcut: sin paginación, agregarla si la lista de usuarios crece
    return list(db.scalars(select(Usuario).order_by(Usuario.nombre)))


def obtener(db: Session, id_usuario: int) -> Usuario:
    usuario = db.get(Usuario, id_usuario)
    if usuario is None:
        raise UsuarioNoEncontrado()
    return usuario


def crear(db: Session, datos: UsuarioCreate) -> Usuario:
    usuario = Usuario(
        **datos.model_dump(exclude={"password"}),
        pass_hash=hashear_password(datos.password),
    )
    db.add(usuario)
    _guardar(db)
    return usuario


def actualizar(
    db: Session, id_usuario: int, datos: UsuarioUpdate, id_actual: int
) -> Usuario:
    cambios = datos.model_dump(exclude_unset=True)

    # Un administrador no puede dejarse a sí mismo sin acceso
    # shortcut: no cubre dos admins desactivándose a la vez; bloquear filas si importa
    if id_usuario == id_actual and (
        cambios.get("estado") == "inactivo" or cambios.get("rol") == "vendedor"
    ):
        raise CambioPropioNoPermitido()

    usuario = obtener(db, id_usuario)
    password = cambios.pop("password", None)
    if password:
        usuario.pass_hash = hashear_password(password)

    # Cierra la sesión; al reactivar, el token anterior no vuelve a servir
    if password or cambios.get("estado") == "inactivo":
        usuario.sesion = None

    for campo, valor in cambios.items():
        setattr(usuario, campo, valor)

    _guardar(db)
    return usuario