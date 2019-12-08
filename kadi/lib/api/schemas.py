from marshmallow import fields

from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema


class AccessTokenScopeSchema(KadiSchema):
    object = fields.Str(dump_only=True)

    action = fields.Str(dump_only=True)


class AccessTokenSchema(KadiSchema):
    id = fields.Integer(dump_only=True)

    name = fields.Str(dump_only=True)

    created_at = fields.DateTime(dump_only=True)

    expires_at = fields.DateTime(dump_only=True)

    is_expired = fields.Boolean(dump_only=True)

    scopes = fields.Nested(AccessTokenScopeSchema, many=True, dump_only=True)

    _actions = fields.Method('generate_actions')

    def generate_actions(self, obj):
        actions = {
            'remove': url_for('api.remove_access_token', id=obj.id),
        }

        return actions
