from flask import Blueprint, jsonify

from middleware.auth import require_auth, require_role
from services import relatorio_service

bp = Blueprint("relatorios", __name__, url_prefix="/relatorios")


@bp.get("/vendas")
@require_auth
@require_role("admin")
def relatorio_vendas():
    return jsonify({"dados": relatorio_service.vendas(), "sucesso": True}), 200
