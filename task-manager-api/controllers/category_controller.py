from flask import Blueprint, request, jsonify
from middleware.auth import require_auth, require_role
from schemas.category_schema import CategoryCreateSchema, CategoryUpdateSchema
from services import category_service

category_bp = Blueprint('categories', __name__)


@category_bp.route('/categories', methods=['GET'])
def get_categories():
    return jsonify(category_service.list_categories()), 200


@category_bp.route('/categories', methods=['POST'])
@require_auth
def create_category():
    payload = CategoryCreateSchema().load(request.get_json() or {})
    return jsonify(category_service.create_category(payload)), 201


@category_bp.route('/categories/<int:cat_id>', methods=['PUT'])
@require_auth
def update_category(cat_id):
    payload = CategoryUpdateSchema().load(request.get_json() or {})
    return jsonify(category_service.update_category(cat_id, payload)), 200


@category_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_category(cat_id):
    category_service.delete_category(cat_id)
    return jsonify({'message': 'Categoria deletada'}), 200
