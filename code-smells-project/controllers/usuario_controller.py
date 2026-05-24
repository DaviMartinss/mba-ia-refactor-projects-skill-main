from flask import Blueprint, jsonify, request

from middleware.auth import require_auth
from services import auth_service, usuario_service
from utils.dto import usuario_dto
from utils.validators import validate_login_payload

bp = Blueprint("usuarios", __name__)


@bp.get("/usuarios")
@require_auth
def listar_usuarios():
    return jsonify({"dados": usuario_service.listar(), "sucesso": True}), 200


@bp.get("/usuarios/<int:usuario_id>")
@require_auth
def buscar_usuario(usuario_id):
    return jsonify({"dados": usuario_service.buscar(usuario_id), "sucesso": True}), 200


@bp.post("/usuarios")
def criar_usuario():
    usuario_id = usuario_service.criar(request.get_json(silent=True))
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


@bp.post("/login")
def login():
    email, senha = validate_login_payload(request.get_json(silent=True))
    usuario = auth_service.autenticar(email, senha)
    if not usuario:
        return (
            jsonify({"error": {"code": "invalid_credentials", "message": "Email ou senha inválidos"}}),
            401,
        )
    token = auth_service.emitir_token(usuario)
    return (
        jsonify(
            {
                "dados": {"token": token, "usuario": usuario_dto(usuario)},
                "sucesso": True,
                "mensagem": "Login OK",
            }
        ),
        200,
    )
