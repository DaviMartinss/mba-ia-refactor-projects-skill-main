from flask import Blueprint, request, jsonify, g
from middleware.auth import require_auth
from schemas.task_schema import TaskCreateSchema, TaskUpdateSchema
from services import task_service

task_bp = Blueprint('tasks', __name__)


@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(task_service.list_tasks()), 200


@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    return jsonify(task_service.search_tasks(
        query_text=request.args.get('q', ''),
        status=request.args.get('status', ''),
        priority=request.args.get('priority', ''),
        user_id=request.args.get('user_id', ''),
    )), 200


@task_bp.route('/tasks/stats', methods=['GET'])
def stats():
    return jsonify(task_service.task_stats()), 200


@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    return jsonify(task_service.get_task(task_id)), 200


@task_bp.route('/tasks', methods=['POST'])
@require_auth
def create_task():
    payload = TaskCreateSchema().load(request.get_json() or {})
    return jsonify(task_service.create_task(payload)), 201


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@require_auth
def update_task(task_id):
    payload = TaskUpdateSchema().load(request.get_json() or {})
    return jsonify(task_service.update_task(task_id, payload)), 200


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@require_auth
def delete_task(task_id):
    task_service.delete_task(task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200
