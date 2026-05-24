import logging
from werkzeug.exceptions import NotFound, Conflict
from database import db
from models.user import User
from repositories import user_repository, task_repository
from schemas.user_schema import user_to_public_dict

log = logging.getLogger(__name__)


def list_users():
    users = user_repository.list_all()
    return [{**user_to_public_dict(u), 'task_count': len(u.tasks)} for u in users]


def get_user(user_id):
    user = user_repository.get(user_id)
    if not user:
        raise NotFound('Usuário não encontrado')
    data = user_to_public_dict(user)
    data['tasks'] = [
        {
            'id': t.id, 'title': t.title, 'description': t.description,
            'status': t.status, 'priority': t.priority,
            'user_id': t.user_id, 'category_id': t.category_id,
            'created_at': str(t.created_at), 'updated_at': str(t.updated_at),
            'due_date': str(t.due_date) if t.due_date else None,
            'tags': t.tags.split(',') if t.tags else [],
        }
        for t in user.tasks
    ]
    return data


def create_user(payload, allow_role=False):
    if user_repository.find_by_email(payload['email']):
        raise Conflict('Email já cadastrado')
    user = User(
        name=payload['name'],
        email=payload['email'],
        role=payload.get('role', 'user') if allow_role else 'user',
    )
    user.set_password(payload['password'])
    user_repository.save(user)
    log.info('user.created id=%s', user.id)
    return user_to_public_dict(user)


def update_user(user_id, payload, allow_role_change=False):
    user = user_repository.get(user_id)
    if not user:
        raise NotFound('Usuário não encontrado')

    if 'email' in payload:
        existing = user_repository.find_by_email(payload['email'])
        if existing and existing.id != user_id:
            raise Conflict('Email já cadastrado')
        user.email = payload['email']
    if 'name' in payload:
        user.name = payload['name']
    if 'password' in payload:
        user.set_password(payload['password'])
    if 'active' in payload:
        user.active = payload['active']
    if 'role' in payload and allow_role_change:
        user.role = payload['role']

    db.session.commit()
    log.info('user.updated id=%s', user.id)
    return user_to_public_dict(user)


def delete_user(user_id):
    user = user_repository.get(user_id)
    if not user:
        raise NotFound('Usuário não encontrado')
    try:
        task_repository.delete_by_user(user_id)
        user_repository.delete(user)
    except Exception:
        db.session.rollback()
        raise
    log.info('user.deleted id=%s', user_id)
