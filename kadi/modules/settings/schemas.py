from marshmallow import fields
from marshmallow.validate import Length

from kadi.lib.conversion import normalize, strip
from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema, NonEmptyStr
from kadi.modules.records.extras import Extras
from kadi.modules.settings.models import MetadataTemplate


class MetadataTemplateSchema(KadiSchema):
    """Schema to represent templates for extra record metadata.

    See :class:`.MetadataTemplate`.
    """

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

    _links = fields.Method('_generate_links')

    _actions = fields.Method('_generate_actions')

    def _generate_actions(self, obj):
        actions = {
            'edit': url_for('api.edit_metadata_template', id=obj.id),
            'remove': url_for('api.remove_metadata_template', id=obj.id),
        }

        return actions

    def _generate_links(self, obj):
        links = {
            'self': url_for('api.get_metadata_template', id=obj.id),
        }

        return links
