from flask import Blueprint, jsonify, request

from middleware.auth import require_auth
from services import pedido_service
from utils.validators import validate_pedido_payload

bp = Blueprint("pedidos", __name__, url_prefix="/pedidos")


@bp.post("")
@require_auth
def criar_pedido():
    usuario_id, itens = validate_pedido_payload(request.get_json(silent=True))
    resultado = pedido_service.criar(usuario_id, itens)
    return (
        jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}),
        201,
    )


@bp.get("")
@require_auth
def listar_todos_pedidos():
    return jsonify({"dados": pedido_service.listar(), "sucesso": True}), 200


@bp.get("/usuario/<int:usuario_id>")
@require_auth
def listar_pedidos_usuario(usuario_id):
    return jsonify({"dados": pedido_service.listar_por_usuario(usuario_id), "sucesso": True}), 200


@bp.put("/<int:pedido_id>/status")
@require_auth
def atualizar_status_pedido(pedido_id):
    novo_status = (request.get_json(silent=True) or {}).get("status", "")
    pedido_service.atualizar_status(pedido_id, novo_status)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
