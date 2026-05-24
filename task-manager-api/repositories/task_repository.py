from sqlalchemy.orm import joinedload
from database import db
from models.task import Task


def list_all(eager=False):
    query = Task.query
    if eager:
        query = query.options(joinedload(Task.user), joinedload(Task.category))
    return query.all()


def get(task_id):
    return db.session.get(Task, task_id)


def list_by_user(user_id):
    return Task.query.filter_by(user_id=user_id).all()


def delete_by_user(user_id):
    Task.query.filter_by(user_id=user_id).delete(synchronize_session=False)


def save(task):
    db.session.add(task)
    db.session.commit()
    return task


def delete(task):
    db.session.delete(task)
    db.session.commit()


def count_by_status(status):
    return Task.query.filter_by(status=status).count()


def count_by_priority(priority):
    return Task.query.filter_by(priority=priority).count()


def count_total():
    return Task.query.count()


def search(query_text=None, status=None, priority=None, user_id=None):
    q = Task.query
    if query_text:
        like = f'%{query_text}%'
        q = q.filter(db.or_(Task.title.like(like), Task.description.like(like)))
    if status:
        q = q.filter(Task.status == status)
    if priority:
        q = q.filter(Task.priority == int(priority))
    if user_id:
        q = q.filter(Task.user_id == int(user_id))
    return q.all()


def created_since(since_dt):
    return Task.query.filter(Task.created_at >= since_dt).count()


def completed_since(since_dt):
    return Task.query.filter(Task.status == 'done', Task.updated_at >= since_dt).count()
