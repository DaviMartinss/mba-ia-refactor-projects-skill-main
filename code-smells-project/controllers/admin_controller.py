from flask import Blueprint, jsonify

from db.connection import get_db
from middleware.auth import require_auth, require_role

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.post("/reset-db")
@require_auth
@require_role("admin")
def reset_database():
    db = get_db()
    db.execute("DELETE FROM itens_pedido")
    db.execute("DELETE FROM pedidos")
    db.execute("DELETE FROM produtos")
    db.execute("DELETE FROM usuarios")
    db.commit()
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200
