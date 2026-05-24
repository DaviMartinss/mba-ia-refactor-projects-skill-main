from marshmallow import Schema, fields, validate


class CategoryCreateSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(load_default='')
    color = fields.Str(load_default='#000000', validate=validate.Length(equal=7))


class CategoryUpdateSchema(Schema):
    name = fields.Str(validate=validate.Length(min=1, max=100))
    description = fields.Str()
    color = fields.Str(validate=validate.Length(equal=7))


def category_to_dict(category, task_count=None):
    data = {
        'id': category.id,
        'name': category.name,
        'description': category.description,
        'color': category.color,
        'created_at': str(category.created_at),
    }
    if task_count is not None:
        data['task_count'] = task_count
    return data
