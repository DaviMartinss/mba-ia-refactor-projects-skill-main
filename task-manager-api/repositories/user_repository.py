from database import db
from models.user import User


def list_all():
    return User.query.all()


def get(user_id):
    return db.session.get(User, user_id)


def find_by_email(email):
    return User.query.filter_by(email=email).first()


def save(user):
    db.session.add(user)
    db.session.commit()
    return user


def delete(user):
    db.session.delete(user)
    db.session.commit()


def count_total():
    return User.query.count()
