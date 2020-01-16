from marshmallow import fields

from kadi.lib.schemas import KadiSchema
from kadi.modules.accounts.schemas import UserSchema


class TaskSchema(KadiSchema):
    """Schema to represent tasks.

    See :class:`.Task`.
    """

    id = fields.Str(dump_only=True)

    name = fields.Str(dump_only=True)

    arguments = fields.Raw(dump_only=True)

    state = fields.Str(dump_only=True)

    progress = fields.Integer(dump_only=True)

    result = fields.Raw(dump_only=True)

    creator = fields.Nested(UserSchema, dump_only=True)

    created_at = fields.DateTime(dump_only=True)

    last_modified = fields.DateTime(dump_only=True)
