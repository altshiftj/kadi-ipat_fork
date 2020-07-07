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
# pylint: disable=missing-function-docstring
from functools import partial

from flask import request

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import json_response
from kadi.lib.api.core import scopes_required
from kadi.lib.resources.api import change_role
from kadi.modules.accounts.models import User
from kadi.modules.errors.utils import json_error_response
from kadi.modules.groups.core import update_group
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import UserRoleSchema


api = partial(api.route, methods=["PATCH"])


@api("/groups/<int:id>")
@permission_required("update", "group", "id")
@scopes_required("group.update")
def edit_group(id):
    """Update an existing group.

    :reqjson string identifier: (optional) See :attr:`.Group.identifier`.
    :reqjson string title: (optional) See :attr:`.Group.title`.
    :reqjson string description: (optional) See :attr:`.Group.description`.
    :reqjson string visibility: (optional) See :attr:`.Group.visibility`.
    :reqjson array tags: (optional) Array of strings.

    :status 201: Return the updated group.
    :status 400: Invalid request object.
    :status 409: A conflict occured while trying to update the group.
    """
    group = Group.query.get_active_or_404(id)

    schema = GroupSchema(previous_group=group, exclude=["id"], partial=True)
    data = schema.load_or_400(request.get_json())

    if not update_group(group, **data):
        return json_error_response(409, description="Error updating group.")

    db.session.commit()

    schema = GroupSchema()
    group = schema.dump(group)

    return json_response(200, group)


@api("/groups/<int:group_id>/members/<int:user_id>")
@permission_required("members", "group", "group_id")
@scopes_required("group.members")
def change_group_member(group_id, user_id):
    group = Group.query.get_active_or_404(group_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=["role.name"])
    data = schema.load_or_400(request.get_json())

    return change_role(user, group, data["role"]["name"])
