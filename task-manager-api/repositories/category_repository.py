from database import db
from models.category import Category


def list_all():
    return Category.query.all()


def get(category_id):
    return db.session.get(Category, category_id)


def save(category):
    db.session.add(category)
    db.session.commit()
    return category


def delete(category):
    db.session.delete(category)
    db.session.commit()


def count_total():
    return Category.query.count()
