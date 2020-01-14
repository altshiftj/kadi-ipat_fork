from marshmallow import fields, post_dump

from kadi.lib.schemas import KadiSchema
from kadi.modules.accounts.schemas import UserSchema
from kadi.modules.accounts.users import get_permitted_users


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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.permitted_users = [u.id for u in get_permitted_users()]

    @post_dump
    def _post_dump(self, data, **kwargs):
        if ('creator' in data and data['creator']['id']
                not in self.permitted_users):
            del data['creator']

        return data
