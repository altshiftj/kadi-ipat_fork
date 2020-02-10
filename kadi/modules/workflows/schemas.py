from marshmallow import fields
from marshmallow.validate import Length

from kadi.lib.conversion import normalize, strip
from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema, NonEmptyStr

from .models import Workflow


class WorkflowSchema(KadiSchema):
    """Schema to represent workflows.

    See :class:`.Workflow`.
    """

    id = fields.Integer(dump_only=True)

    name = NonEmptyStr(
        required=True,
        filters=[strip, normalize],
        validate=[Length(max=Workflow.Meta.constraints
                             ['name']['length']['max'])],
    )

    data = fields.Dict(required=True)

    created_at = fields.DateTime(dump_only=True)

    last_modified = fields.DateTime(dump_only=True)

    _links = fields.Method('_generate_links')

    _actions = fields.Method('_generate_actions')

    def _generate_links(self, obj):
        links = {
            'self': url_for('api.get_workflow', id=obj.id),
        }

        return links

    def _generate_actions(self, obj):
        actions = {
            'edit': url_for('api.edit_workflow', id=obj.id),
            'remove': url_for('api.remove_workflow', id=obj.id),
        }

        return actions
