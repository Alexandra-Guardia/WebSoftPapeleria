from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from collections.abc import Callable

from app.core.security import hashear_password
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.schemas import UsuarioCreate, UsuarioUpdate
from app.modules.historial import service as historial

# Código de MySQL para un valor duplicado en una clave única
ER_DUP_ENTRY = 1062


class UsuarioNoEncontrado(Exception):
    pass


class TelefonoDuplicado(Exception):
    pass


class CambioPropioNoPermitido(Exception):
    pass


def _guardar(db: Session, operacion: Callable[[], None]) -> None:
    try:
        operacion() 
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


def crear(db: Session, datos: UsuarioCreate, id_actual: int, ip: str | None = None) -> Usuario:
    usuario = Usuario(**datos.model_dump(exclude={"password"}),pass_hash=hashear_password(datos.password))
    db.add(usuario)
    _guardar(db, db.flush)  
    historial.registrar(db,tabla=Usuario.__tablename__,id_registro=usuario.id_usuario,accion=historial.INSERTAR,id_usuario=id_actual,ip=ip,despues=datos.model_dump())
    _guardar(db, db.commit)
    return usuario


def actualizar(db: Session,id_usuario: int,datos: UsuarioUpdate,id_actual: int,ip: str | None = None) -> Usuario:
    cambios = datos.model_dump(exclude_unset=True)

    if id_usuario == id_actual and (
        cambios.get("estado") == "inactivo" or cambios.get("rol") == "vendedor"
    ):
        raise CambioPropioNoPermitido()

    usuario = obtener(db, id_usuario)
    password = cambios.pop("password", None)
    antes = {campo: getattr(usuario, campo) for campo in cambios}
    despues = dict(cambios)
    if password:
        usuario.pass_hash = hashear_password(password)
        despues["cambio_password"] = True  

    if password or cambios.get("estado") == "inactivo":
        usuario.sesion = None

    for campo, valor in cambios.items():
        setattr(usuario, campo, valor)

    historial.registrar(
        db,
        tabla=Usuario.__tablename__,
        id_registro=id_usuario,
        accion=historial.ACTUALIZAR,
        id_usuario=id_actual,
        ip=ip,
        antes=antes,
        despues=despues,
    )
    _guardar(db, db.commit)
    return usuario