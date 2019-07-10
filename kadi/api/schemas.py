from marshmallow import fields, Schema

from kadi.lib.flask import url_for

class AccessTokenSchema(Schema):
    id = fields.Integer()

    name = fields.Str()

    created_at = fields.Date()

    expires_at = fields.Date()

    is_expired = fields.Boolean()

    _actions = fields.Method('generate_actions')

    def generate_actions(self, obj):
        actions = {
            'remove': url_for('api.remove_access_token', id=obj.id),
        }

        return actions
