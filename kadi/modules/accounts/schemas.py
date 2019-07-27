from flask import g
from marshmallow import fields

from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema

class IdentitySchema(KadiSchema):
    type = fields.Str(dumpy_only=True, dump_to='identity_type')

    identity_name = fields.Method('get_identity_name')

    title = fields.Str(dumpy_only=True)

    identifier = fields.Str(dumpy_only=True)

    def get_identity_name(self, obj):
        return obj.Meta.identity_type['name']

class UserSchema(KadiSchema):
    id = fields.Integer(dumpy_only=True)

    last_seen = fields.Date(dumpy_only=True)

    created_at = fields.Date(dumpy_only=True)

    last_modified = fields.Date(dumpy_only=True)

    identity = fields.Nested(IdentitySchema)

    _links = fields.Method('generate_links')

    def generate_links(self, obj):
        links = {
            'self': url_for('api.get_user', id=obj.id),
            'identities': url_for('api.get_user_identities', id=obj.id),
            'groups': url_for('api.get_user_groups', id=obj.id),
            'records': url_for('api.get_user_records', id=obj.id),
            'collections': url_for('api.get_user_collections', id=obj.id),
        }

        if obj.image_name:
            links['image'] = url_for(
                'api.preview_user_image',
                id=obj.id,
                _external=True,
            )

        if g.internal_api_call:
            links['view'] = url_for(
                'accounts.view_user',
                 id=obj.id,
                _external=True,
            )

        return links
