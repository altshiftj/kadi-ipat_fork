# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from marshmallow import fields

from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema
from kadi.modules.accounts.schemas import UserSchema
from kadi.modules.groups.schemas import GroupSchema

from .utils import get_action_description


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


class UserRoleSchema(KadiSchema):
    """Schema to represent user roles.

    :param record: (optional) A record that the current user role refers to.
        Will be used to build endpoints for corresponding actions.
    :param collection: (optional) A collection that the current user role
        refers to. Will be used to build endpoints for corresponding actions.
    :param group: (optional) A group that the current user role refers to. Will
        be used to build endpoints for corresponding actions.
    """

    user = fields.Nested(UserSchema, required=True)

    role = fields.Nested(RoleSchema, required=True)

    _actions = fields.Method('_generate_actions')

    def __init__(self, record=None, collection=None, group=None, **kwargs):
        super().__init__(**kwargs)
        self.record = record
        self.collection = collection
        self.group = group

    def dump_from_query(self, query):
        """Serialize a query consisting of user roles using this schema.

        :param query: A query yielding tuples each containing a user and a
            corresponding role.
        :return: The serialized query.
        """
        user_roles = [{
            'user': user,
            'role': role,
        } for user, role in query]

        return self.dump(user_roles, many=True)

    def _generate_actions(self, obj):
        actions = {}

        if not isinstance(obj, dict):
            return actions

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
    """Schema to represent group roles.

    :param record: (optional) A record that the current group role refers to.
        Will be used to build endpoints for corresponding actions.
    :param collection: (optional) A collection that the current group role
        refers to. Will be used to build endpoints for corresponding actions.
    """

    group = fields.Nested(GroupSchema, required=True)

    role = fields.Nested(RoleSchema, required=True)

    _actions = fields.Method('_generate_actions')

    def __init__(self, record=None, collection=None, **kwargs):
        super().__init__(**kwargs)
        self.record = record
        self.collection = collection

    def dump_from_query(self, query):
        """Serialize a query consisting of group roles using this schema.

        :param query: A query yielding tuples each containing a group and a
            corresponding role.
        :return: The serialized query.
        """
        group_roles = [{
            'group': group,
            'role': role,
        } for group, role in query]

        return self.dump(group_roles, many=True)

    def _generate_actions(self, obj):
        actions = {}

        if not isinstance(obj, dict):
            return actions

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
