from db.connection import get_db


def listar_todos():
    return get_db().execute("SELECT * FROM pedidos").fetchall()


def listar_por_usuario(usuario_id):
    return get_db().execute(
        "SELECT * FROM pedidos WHERE usuario_id = ?", (usuario_id,)
    ).fetchall()


def itens_por_pedido_ids(pedido_ids):
    if not pedido_ids:
        return []
    placeholders = ",".join("?" for _ in pedido_ids)
    return get_db().execute(
        f"""
        SELECT ip.*, p.nome AS produto_nome
        FROM itens_pedido ip
        LEFT JOIN produtos p ON p.id = ip.produto_id
        WHERE ip.pedido_id IN ({placeholders})
        """,
        list(pedido_ids),
    ).fetchall()


def atualizar_status(pedido_id, novo_status):
    db = get_db()
    db.execute(
        "UPDATE pedidos SET status = ? WHERE id = ?",
        (novo_status, pedido_id),
    )
    db.commit()


def contar():
    return get_db().execute("SELECT COUNT(*) AS c FROM pedidos").fetchone()["c"]


def contar_por_status(status):
    return get_db().execute(
        "SELECT COUNT(*) AS c FROM pedidos WHERE status = ?", (status,)
    ).fetchone()["c"]


def soma_total():
    row = get_db().execute("SELECT SUM(total) AS s FROM pedidos").fetchone()
    return row["s"] or 0
