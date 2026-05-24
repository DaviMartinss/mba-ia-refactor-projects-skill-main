from flask import Blueprint, request, jsonify, g
from middleware.auth import require_auth, require_role
from schemas.user_schema import UserCreateSchema, UserUpdateSchema, LoginSchema
from services import user_service
from services.auth_service import authenticate, issue_token

user_bp = Blueprint('users', __name__)


@user_bp.route('/users', methods=['GET'])
def get_users():
    return jsonify(user_service.list_users()), 200


@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    return jsonify(user_service.get_user(user_id)), 200


@user_bp.route('/users', methods=['POST'])
def create_user():
    payload = UserCreateSchema().load(request.get_json() or {})
    allow_role = bool(getattr(g, 'role', None) == 'admin')
    return jsonify(user_service.create_user(payload, allow_role=allow_role)), 201


@user_bp.route('/users/<int:user_id>', methods=['PUT'])
@require_auth
def update_user(user_id):
    payload = UserUpdateSchema().load(request.get_json() or {})
    allow_role_change = g.role == 'admin'
    return jsonify(user_service.update_user(user_id, payload, allow_role_change=allow_role_change)), 200


@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_user(user_id):
    user_service.delete_user(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    from services import task_service
    return jsonify(task_service.list_tasks_for_user(user_id)), 200


@user_bp.route('/login', methods=['POST'])
def login():
    payload = LoginSchema().load(request.get_json() or {})
    user = authenticate(payload['email'], payload['password'])
    token = issue_token(user)
    from schemas.user_schema import user_to_public_dict
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user_to_public_dict(user),
        'token': token,
    }), 200
