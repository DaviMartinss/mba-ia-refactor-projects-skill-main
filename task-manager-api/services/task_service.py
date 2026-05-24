import logging
from werkzeug.exceptions import NotFound
from database import db
from models.task import Task
from repositories import task_repository, user_repository, category_repository
from schemas.task_schema import task_to_dict
from utils.constants import VALID_TASK_STATUSES, CLOSED_TASK_STATUSES
from utils.time import utcnow

log = logging.getLogger(__name__)


def _assert_user(user_id):
    if user_id and not user_repository.get(user_id):
        raise NotFound('Usuário não encontrado')


def _assert_category(category_id):
    if category_id and not category_repository.get(category_id):
        raise NotFound('Categoria não encontrada')


def _normalize_tags(tags):
    if tags is None:
        return None
    if isinstance(tags, list):
        return ','.join(tags)
    return tags


def list_tasks():
    tasks = task_repository.list_all(eager=True)
    return [task_to_dict(t, include_related_names=True) for t in tasks]


def get_task(task_id):
    task = task_repository.get(task_id)
    if not task:
        raise NotFound('Task não encontrada')
    return task_to_dict(task)


def create_task(payload):
    _assert_user(payload.get('user_id'))
    _assert_category(payload.get('category_id'))

    task = Task(
        title=payload['title'],
        description=payload.get('description', ''),
        status=payload.get('status', 'pending'),
        priority=payload.get('priority', 3),
        user_id=payload.get('user_id'),
        category_id=payload.get('category_id'),
        due_date=_to_datetime(payload.get('due_date')),
        tags=_normalize_tags(payload.get('tags')),
    )
    task_repository.save(task)
    log.info('task.created id=%s title=%s', task.id, task.title)
    return task_to_dict(task)


def update_task(task_id, payload):
    task = task_repository.get(task_id)
    if not task:
        raise NotFound('Task não encontrada')

    if 'user_id' in payload:
        _assert_user(payload['user_id'])
    if 'category_id' in payload:
        _assert_category(payload['category_id'])

    for field in ('title', 'description', 'status', 'priority', 'user_id', 'category_id'):
        if field in payload:
            setattr(task, field, payload[field])
    if 'due_date' in payload:
        task.due_date = _to_datetime(payload['due_date'])
    if 'tags' in payload:
        task.tags = _normalize_tags(payload['tags'])

    task.updated_at = utcnow()
    db.session.commit()
    log.info('task.updated id=%s', task.id)
    return task_to_dict(task)


def delete_task(task_id):
    task = task_repository.get(task_id)
    if not task:
        raise NotFound('Task não encontrada')
    task_repository.delete(task)
    log.info('task.deleted id=%s', task_id)


def search_tasks(query_text=None, status=None, priority=None, user_id=None):
    return [task_to_dict(t) for t in task_repository.search(query_text, status, priority, user_id)]


def task_stats():
    total = task_repository.count_total()
    counts = {s: task_repository.count_by_status(s) for s in VALID_TASK_STATUSES}
    overdue = sum(
        1 for t in task_repository.list_all()
        if t.due_date and t.due_date < utcnow() and t.status not in CLOSED_TASK_STATUSES
    )
    done = counts['done']
    return {
        'total': total,
        'pending': counts['pending'],
        'in_progress': counts['in_progress'],
        'done': done,
        'cancelled': counts['cancelled'],
        'overdue': overdue,
        'completion_rate': round((done / total) * 100, 2) if total > 0 else 0,
    }


def list_tasks_for_user(user_id):
    if not user_repository.get(user_id):
        raise NotFound('Usuário não encontrado')
    tasks = task_repository.list_by_user(user_id)
    result = []
    for t in tasks:
        data = {
            'id': t.id,
            'title': t.title,
            'description': t.description,
            'status': t.status,
            'priority': t.priority,
            'created_at': str(t.created_at),
            'due_date': str(t.due_date) if t.due_date else None,
            'overdue': t.is_overdue(),
        }
        result.append(data)
    return result


def _to_datetime(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    return datetime.combine(value, datetime.min.time())
