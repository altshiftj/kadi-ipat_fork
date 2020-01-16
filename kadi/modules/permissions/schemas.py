from marshmallow import fields

from .utils import get_action_description
from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema
from kadi.modules.accounts.schemas import UserSchema
from kadi.modules.groups.schemas import GroupSchema


class PermissionSchema(KadiSchema):
    """Schema to represent permissions.

    See :class:`.Permission`.
    """

    action = fields.Str(dump_only=True)

    object = fields.Str(dump_only=True)

    description = fields.Method('_generate_description')

    def _generate_description(self, obj):
        if isinstance(obj, dict):
            return obj['description']

        return get_action_description(obj.action, obj.object)


class RoleSchema(KadiSchema):
    """Schema to represent roles.

    See :class:`.Role`.
    """

    name = fields.Str(required=True)

    permissions = fields.Nested(PermissionSchema, many=True, dump_only=True)

    @classmethod
    def dump_from_model(cls, model):
        items = [{
            'name': role,
            'permissions': [{
                'action': action,
                'description': get_action_description(
                    action,
                    model.__tablename__,
                )
            } for action in actions],
        } for role, actions in model.Meta.permissions['roles']]

        return cls(many=True).dump(items)


class UserRoleSchema(KadiSchema):
    """Schema to represent a user's roles."""

    user = fields.Nested(UserSchema, required=True)

    role = fields.Nested(RoleSchema, required=True)

    _actions = fields.Method('_generate_actions')

    def __init__(self, record=None, collection=None, group=None, **kwargs):
        super().__init__(**kwargs)
        self.record = record
        self.collection = collection
        self.group = group

    def dump_from_query(self, query):
        items = [{
            'user': user,
            'role': role,
        } for user, role in query]

        return self.dump(items, many=True)

    def _generate_actions(self, obj):
        actions = {}

        if self.record:
            actions['add_role'] = url_for(
                'api.add_record_user_role',
                id=self.record.id,
            )

            actions['remove_role'] = url_for(
                'api.remove_record_user_role',
                record_id=self.record.id,
                user_id=obj['user'].id,
            )

            actions['change_role'] = url_for(
                'api.change_record_user_role',
                record_id=self.record.id,
                user_id=obj['user'].id,
            )

        if self.collection:
            actions['add_role'] = url_for(
                'api.add_collection_user_role',
                id=self.collection.id,
            )

            actions['remove_role'] = url_for(
                'api.remove_collection_user_role',
                collection_id=self.collection.id,
                user_id=obj['user'].id,
            )

            actions['change_role'] = url_for(
                'api.change_collection_user_role',
                collection_id=self.collection.id,
                user_id=obj['user'].id,
            )

        if self.group:
            actions['add_member'] = url_for(
                'api.add_group_member',
                id=self.group.id,
            )

            actions['remove_member'] = url_for(
                'api.remove_group_member',
                group_id=self.group.id,
                user_id=obj['user'].id,
            )

            actions['change_member'] = url_for(
                'api.change_group_member',
                group_id=self.group.id,
                user_id=obj['user'].id,
            )

        return actions


class GroupRoleSchema(KadiSchema):
    """Schema to represent a groups's roles."""

    group = fields.Nested(GroupSchema, required=True)

    role = fields.Nested(RoleSchema, required=True)

    _actions = fields.Method('_generate_actions')

    def __init__(self, record=None, collection=None, **kwargs):
        super().__init__(**kwargs)
        self.record = record
        self.collection = collection

    def dump_from_query(self, query):
        items = [{
            'group': group,
            'role': role,
        } for group, role in query]

        return self.dump(items, many=True)

    def _generate_actions(self, obj):
        actions = {}

        if self.record:
            actions['add_role'] = url_for(
                'api.add_record_group_role',
                id=self.record.id,
            )

            actions['remove_role'] = url_for(
                'api.remove_record_group_role',
                record_id=self.record.id,
                group_id=obj['group'].id,
            )

            actions['change_role'] = url_for(
                'api.change_record_group_role',
                record_id=self.record.id,
                group_id=obj['group'].id,
            )

        if self.collection:
            actions['add_role'] = url_for(
                'api.add_collection_group_role',
                id=self.collection.id,
            )

            actions['remove_role'] = url_for(
                'api.remove_collection_group_role',
                collection_id=self.collection.id,
                group_id=obj['group'].id,
            )

            actions['change_role'] = url_for(
                'api.change_collection_group_role',
                collection_id=self.collection.id,
                group_id=obj['group'].id,
            )

        return actions
