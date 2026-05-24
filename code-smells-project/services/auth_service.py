import datetime

import bcrypt
import jwt

from config import Config
from middleware.error_handler import ConflictError
from repositories import usuario_repository


def hash_senha(senha):
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def verificar_senha(senha, senha_hash):
    try:
        return bcrypt.checkpw(senha.encode(), senha_hash.encode())
    except ValueError:
        return False


def emitir_token(usuario):
    payload = {
        "sub": usuario["id"],
        "role": usuario["tipo"],
        "email": usuario["email"],
        "exp": datetime.datetime.now(datetime.timezone.utc)
        + datetime.timedelta(hours=Config.JWT_EXP_HOURS),
        "iat": datetime.datetime.now(datetime.timezone.utc),
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")


def registrar_usuario(nome, email, senha, tipo="cliente"):
    if usuario_repository.buscar_por_email(email):
        raise ConflictError("Email já cadastrado")
    return usuario_repository.criar(nome, email, hash_senha(senha), tipo)


def autenticar(email, senha):
    usuario = usuario_repository.buscar_por_email(email)
    if usuario and verificar_senha(senha, usuario["senha_hash"]):
        return usuario
    return None
