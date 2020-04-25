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

from flask import abort, request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import json_response
from kadi.lib.resources.api import add_link, add_role
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.errors.utils import json_error_response
from kadi.modules.groups.core import (
    create_group,
    restore_group as _restore_group,
)
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=['POST'])


@api('/groups')
@permission_required('create', 'group', None)
@scopes_required('group.create')
def new_group():
    """Create a new group.

    :reqjson string identifier: See :attr:`.Group.identifier`.
    :reqjson string title: See :attr:`.Group.title`.
    :reqjson string description: (optional) See :attr:`.Group.description`.
    :reqjson string visibility: (optional) See :attr:`.Group.visibility`.
    :reqjson array tags: (optional) Array of strings.

    :status 201: Return the created group.
    :status 400: Invalid request object.
    :status 409: A conflict occured while trying to create the group.
    """
    schema = GroupSchema(exclude=['id'])
    data = schema.load_or_400(request.get_json())

    group = create_group(**data)
    if not group:
        return json_error_response(409, 'Error creating group.')

    db.session.commit()

    schema = GroupSchema()
    group = schema.dump(group)

    return json_response(201, group)


@api('/groups/<int:id>/restore')
@login_required
@scopes_required()
def restore_group(id):
    group = Group.query.get_or_404(id)

    if group.state != 'deleted' or current_user != group.creator:
        abort(404)

    _restore_group(group)
    db.session.commit()

    schema = GroupSchema()
    group = schema.dump(group)

    return json_response(200, group)


@api('/groups/<int:id>/records')
@permission_required('link', 'group', 'id')
@scopes_required('group.link')
def add_group_record(id):
    group = Group.query.get_active_or_404(id)

    schema = RecordSchema(only=['id'])
    data = schema.load_or_400(request.get_json())

    record = Record.query.get_active_or_404(data['id'])
    return add_link(group.records, record)


@api('/groups/<int:id>/collections')
@permission_required('link', 'group', 'id')
@scopes_required('group.link')
def add_group_collection(id):
    group = Group.query.get_active_or_404(id)

    data = CollectionSchema(only=['id']).load_or_400(request.get_json())
    collection = Collection.query.get_active_or_404(data['id'])

    return add_link(group.collections, collection)


@api('/groups/<int:id>/members')
@permission_required('members', 'group', 'id')
@scopes_required('group.members')
def add_group_member(id):
    group = Group.query.get_active_or_404(id)

    schema = UserRoleSchema(only=['user.id', 'role.name'])
    data = schema.load_or_400(request.get_json())

    user = User.query.get_or_404(data['user']['id'])
    return add_role(user, group, data['role']['name'])
