from collections import defaultdict

from db.connection import get_db
from middleware.error_handler import NotFoundError
from repositories import pedido_repository, produto_repository
from services import notification_service
from utils.dto import pedido_dto
from utils.validators import ValidationError, validate_status_pedido


def _montar_pedidos(rows):
    pedido_ids = [r["id"] for r in rows]
    itens_por_pedido = defaultdict(list)
    for item in pedido_repository.itens_por_pedido_ids(pedido_ids):
        itens_por_pedido[item["pedido_id"]].append(item)
    return [pedido_dto(r, itens_por_pedido[r["id"]]) for r in rows]


def listar():
    return _montar_pedidos(pedido_repository.listar_todos())


def listar_por_usuario(usuario_id):
    return _montar_pedidos(pedido_repository.listar_por_usuario(usuario_id))


def criar(usuario_id, itens):
    db = get_db()

    produtos_map = {}
    total = 0.0
    for item in itens:
        produto = produto_repository.buscar_por_id(item["produto_id"])
        if produto is None:
            raise ValidationError(f"Produto {item['produto_id']} não encontrado")
        if produto["estoque"] < item["quantidade"]:
            raise ValidationError(f"Estoque insuficiente para {produto['nome']}")
        produtos_map[item["produto_id"]] = produto
        total += produto["preco"] * item["quantidade"]

    try:
        db.execute("BEGIN")
        cur = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total),
        )
        pedido_id = cur.lastrowid

        for item in itens:
            produto = produtos_map[item["produto_id"]]
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
                "VALUES (?, ?, ?, ?)",
                (pedido_id, produto["id"], item["quantidade"], produto["preco"]),
            )
            db.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], produto["id"]),
            )
        db.commit()
    except Exception:
        db.rollback()
        raise

    notification_service.notificar_pedido_criado(pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def atualizar_status(pedido_id, novo_status):
    novo_status = validate_status_pedido(novo_status)
    pedidos = [p for p in pedido_repository.listar_todos() if p["id"] == pedido_id]
    if not pedidos:
        raise NotFoundError("Pedido não encontrado")
    pedido_repository.atualizar_status(pedido_id, novo_status)
    notification_service.notificar_status_pedido(pedido_id, novo_status)
