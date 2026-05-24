from middleware.error_handler import NotFoundError
from repositories import usuario_repository
from services import auth_service
from utils.dto import usuario_dto
from utils.validators import validate_usuario_payload


def listar():
    return [usuario_dto(r) for r in usuario_repository.listar_todos()]


def buscar(usuario_id):
    row = usuario_repository.buscar_por_id(usuario_id)
    if not row:
        raise NotFoundError("Usuário não encontrado")
    return usuario_dto(row)


def criar(data):
    payload = validate_usuario_payload(data)
    return auth_service.registrar_usuario(**payload)
