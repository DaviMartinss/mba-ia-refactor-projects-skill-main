from functools import wraps
from flask import request, g
from werkzeug.exceptions import Unauthorized, Forbidden
from services.auth_service import verify_token


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        header = request.headers.get('Authorization', '')
        if not header.startswith('Bearer '):
            raise Unauthorized('missing token')
        payload = verify_token(header[7:])
        g.user_id = payload['sub']
        g.role = payload['role']
        return f(*args, **kwargs)
    return wrapper


def require_role(*roles):
    def deco(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if getattr(g, 'role', None) not in roles:
                raise Forbidden('forbidden')
            return f(*args, **kwargs)
        return wrapper
    return deco
