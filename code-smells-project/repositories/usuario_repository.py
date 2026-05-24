from db.connection import get_db


def listar_todos():
    return get_db().execute("SELECT * FROM usuarios").fetchall()


def buscar_por_id(usuario_id):
    return get_db().execute(
        "SELECT * FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()


def buscar_por_email(email):
    return get_db().execute(
        "SELECT * FROM usuarios WHERE email = ?", (email,)
    ).fetchone()


def criar(nome, email, senha_hash, tipo="cliente"):
    db = get_db()
    cur = db.execute(
        "INSERT INTO usuarios (nome, email, senha_hash, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, senha_hash, tipo),
    )
    db.commit()
    return cur.lastrowid


def contar():
    return get_db().execute("SELECT COUNT(*) AS c FROM usuarios").fetchone()["c"]
