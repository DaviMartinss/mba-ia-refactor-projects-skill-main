from flask import Blueprint, jsonify, request

from services import produto_service
from middleware.auth import require_auth, require_role

bp = Blueprint("produtos", __name__, url_prefix="/produtos")


@bp.get("")
def listar_produtos():
    dados = produto_service.listar()
    return jsonify({"dados": dados, "sucesso": True}), 200


@bp.get("/busca")
def buscar_produtos():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria")
    preco_min = request.args.get("preco_min", type=float)
    preco_max = request.args.get("preco_max", type=float)
    dados = produto_service.pesquisar(termo, categoria, preco_min, preco_max)
    return jsonify({"dados": dados, "total": len(dados), "sucesso": True}), 200


@bp.get("/<int:produto_id>")
def buscar_produto(produto_id):
    return jsonify({"dados": produto_service.buscar(produto_id), "sucesso": True}), 200


@bp.post("")
@require_auth
@require_role("admin")
def criar_produto():
    produto_id = produto_service.criar(request.get_json(silent=True))
    return (
        jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}),
        201,
    )


@bp.put("/<int:produto_id>")
@require_auth
@require_role("admin")
def atualizar_produto(produto_id):
    produto_service.atualizar(produto_id, request.get_json(silent=True))
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


@bp.delete("/<int:produto_id>")
@require_auth
@require_role("admin")
def deletar_produto(produto_id):
    produto_service.deletar(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
