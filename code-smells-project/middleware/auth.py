from functools import wraps

import jwt
from flask import g, jsonify, request

from config import Config


class AuthError(Exception):
    def __init__(self, message, status=401):
        super().__init__(message)
        self.status = status


def _decode(token):
    return jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": {"code": "missing_token", "message": "missing token"}}), 401
        try:
            payload = _decode(header[7:])
        except jwt.PyJWTError:
            return jsonify({"error": {"code": "invalid_token", "message": "invalid token"}}), 401
        g.user_id = payload["sub"]
        g.role = payload.get("role", "cliente")
        return f(*args, **kwargs)

    return wrapper


def require_role(role):
    def deco(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if getattr(g, "role", None) != role:
                return jsonify({"error": {"code": "forbidden", "message": "forbidden"}}), 403
            return f(*args, **kwargs)

        return wrapper

    return deco
