from flask import Blueprint, jsonify

from repositories import pedido_repository, produto_repository, usuario_repository

bp = Blueprint("health", __name__)


@bp.get("/health")
def health_check():
    return (
        jsonify(
            {
                "status": "ok",
                "database": "connected",
                "counts": {
                    "produtos": produto_repository.contar(),
                    "usuarios": usuario_repository.contar(),
                    "pedidos": pedido_repository.contar(),
                },
                "versao": "1.0.0",
            }
        ),
        200,
    )
