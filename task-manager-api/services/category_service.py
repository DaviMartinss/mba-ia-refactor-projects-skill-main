import logging
from werkzeug.exceptions import NotFound
from database import db
from models.category import Category
from models.task import Task
from repositories import category_repository
from schemas.category_schema import category_to_dict

log = logging.getLogger(__name__)


def list_categories():
    categories = category_repository.list_all()
    return [
        category_to_dict(c, task_count=Task.query.filter_by(category_id=c.id).count())
        for c in categories
    ]


def create_category(payload):
    category = Category(
        name=payload['name'],
        description=payload.get('description', ''),
        color=payload.get('color', '#000000'),
    )
    category_repository.save(category)
    log.info('category.created id=%s', category.id)
    return category_to_dict(category)


def update_category(category_id, payload):
    cat = category_repository.get(category_id)
    if not cat:
        raise NotFound('Categoria não encontrada')
    for field in ('name', 'description', 'color'):
        if field in payload:
            setattr(cat, field, payload[field])
    db.session.commit()
    return category_to_dict(cat)


def delete_category(category_id):
    cat = category_repository.get(category_id)
    if not cat:
        raise NotFound('Categoria não encontrada')
    category_repository.delete(cat)
