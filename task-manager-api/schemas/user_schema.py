from marshmallow import Schema, fields, validate
from utils.constants import VALID_USER_ROLES, MIN_PASSWORD_LENGTH


EMAIL_REGEX = r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$'


class UserCreateSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Str(required=True, validate=validate.Regexp(EMAIL_REGEX))
    password = fields.Str(required=True, validate=validate.Length(min=MIN_PASSWORD_LENGTH))
    role = fields.Str(load_default='user', validate=validate.OneOf(VALID_USER_ROLES))


class UserUpdateSchema(Schema):
    name = fields.Str(validate=validate.Length(min=1, max=100))
    email = fields.Str(validate=validate.Regexp(EMAIL_REGEX))
    password = fields.Str(validate=validate.Length(min=MIN_PASSWORD_LENGTH))
    role = fields.Str(validate=validate.OneOf(VALID_USER_ROLES))
    active = fields.Bool()


class LoginSchema(Schema):
    email = fields.Str(required=True)
    password = fields.Str(required=True)


def user_to_public_dict(user):
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'active': user.active,
        'created_at': str(user.created_at),
    }
