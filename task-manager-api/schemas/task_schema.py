from marshmallow import Schema, fields, validate, ValidationError, validates_schema
from utils.constants import (
    VALID_TASK_STATUSES, MIN_TITLE_LENGTH, MAX_TITLE_LENGTH,
    MIN_PRIORITY, MAX_PRIORITY,
)


class TaskCreateSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=MIN_TITLE_LENGTH, max=MAX_TITLE_LENGTH))
    description = fields.Str(load_default='')
    status = fields.Str(load_default='pending', validate=validate.OneOf(VALID_TASK_STATUSES))
    priority = fields.Int(load_default=3, validate=validate.Range(min=MIN_PRIORITY, max=MAX_PRIORITY))
    user_id = fields.Int(load_default=None, allow_none=True)
    category_id = fields.Int(load_default=None, allow_none=True)
    due_date = fields.Date(load_default=None, allow_none=True, format='%Y-%m-%d')
    tags = fields.Raw(load_default=None, allow_none=True)


class TaskUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=MIN_TITLE_LENGTH, max=MAX_TITLE_LENGTH))
    description = fields.Str()
    status = fields.Str(validate=validate.OneOf(VALID_TASK_STATUSES))
    priority = fields.Int(validate=validate.Range(min=MIN_PRIORITY, max=MAX_PRIORITY))
    user_id = fields.Int(allow_none=True)
    category_id = fields.Int(allow_none=True)
    due_date = fields.Date(allow_none=True, format='%Y-%m-%d')
    tags = fields.Raw()


def task_to_dict(task, include_overdue=True, include_related_names=False):
    tags = task.tags.split(',') if task.tags else []
    data = {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'priority': task.priority,
        'user_id': task.user_id,
        'category_id': task.category_id,
        'created_at': str(task.created_at),
        'updated_at': str(task.updated_at),
        'due_date': str(task.due_date) if task.due_date else None,
        'tags': tags,
    }
    if include_overdue:
        data['overdue'] = task.is_overdue()
    if include_related_names:
        data['user_name'] = task.user.name if task.user else None
        data['category_name'] = task.category.name if task.category else None
    return data
