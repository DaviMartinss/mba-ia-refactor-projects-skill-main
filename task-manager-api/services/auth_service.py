from datetime import timedelta
import jwt
from flask import current_app
from werkzeug.exceptions import Unauthorized, Forbidden
from repositories import user_repository
from utils.time import utcnow


class AuthError(Exception):
    pass


def issue_token(user):
    payload = {
        'sub': user.id,
        'role': user.role,
        'iat': utcnow(),
        'exp': utcnow() + timedelta(hours=current_app.config['JWT_EXPIRES_HOURS']),
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')


def verify_token(token):
    try:
        return jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
    except jwt.PyJWTError:
        raise Unauthorized('invalid token')


def authenticate(email, password):
    user = user_repository.find_by_email(email)
    if not user or not user.check_password(password):
        raise Unauthorized('credenciais inválidas')
    if not user.active:
        raise Forbidden('usuário inativo')
    return user
