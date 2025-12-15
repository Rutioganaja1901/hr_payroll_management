from marshmallow import Schema, fields

class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True)

class UserSchema(Schema):
    id = fields.Str()
    name = fields.Str()
    email = fields.Email()
    role = fields.Str()
    salary = fields.Float()
