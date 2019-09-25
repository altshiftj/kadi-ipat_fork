from marshmallow import fields
from marshmallow.validate import Length

from kadi.lib.conversion import normalize, strip
from kadi.lib.flask import url_for
from kadi.lib.schemas import Extras, KadiSchema, NonEmptyStr
from kadi.modules.settings.models import MetadataTemplate


class AccessTokenSchema(KadiSchema):
    id = fields.Integer(dump_only=True)

    name = fields.Str(dump_only=True)

    created_at = fields.DateTime(dump_only=True)

    expires_at = fields.DateTime(dump_only=True)

    is_expired = fields.Boolean(dump_only=True)

    _actions = fields.Method('generate_actions')

    def generate_actions(self, obj):
        actions = {
            'remove': url_for('api.remove_access_token', id=obj.id),
        }

        return actions


class MetadataTemplateSchema(KadiSchema):
    id = fields.Integer(dump_only=True)

    name = NonEmptyStr(
        required=True,
        filters=[strip, normalize],
        validate=[Length(max=MetadataTemplate.Meta.constraints
                             ['name']['length']['max'])],
    )

    data = Extras()

    created_at = fields.DateTime(dump_only=True)

    last_modified = fields.DateTime(dump_only=True)

    _links = fields.Method('generate_links')

    _actions = fields.Method('generate_actions')

    def generate_actions(self, obj):
        actions = {
            'edit': url_for('api.edit_metadata_template', id=obj.id),
            'remove': url_for('api.remove_metadata_template', id=obj.id),
        }

        return actions

    def generate_links(self, obj):
        links = {
            'self': url_for('api.get_metadata_template', id=obj.id),
        }

        return links
