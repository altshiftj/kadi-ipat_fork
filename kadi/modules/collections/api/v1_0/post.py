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
from kadi.modules.collections.core import (
    create_collection,
    restore_collection as _restore_collection,
)
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.errors.utils import json_error_response
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema, UserRoleSchema
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=['POST'])


@api('/collections')
@permission_required('create', 'collection', None)
@scopes_required('collection.create')
def new_collection():
    """Create a new collection.

    :reqjson string identifier: See :attr:`.Collection.identifier`.
    :reqjson string title: See :attr:`.Collection.title`.
    :reqjson string description: (optional) See
        :attr:`.Collection.description`.
    :reqjson string visibility: (optional) See :attr:`.Collection.visibility`.
    :reqjson array tags: (optional) Array of strings.

    :status 201: Return the created collection.
    :status 400: Invalid request object.
    :status 409: A conflict occured while trying to create the collection.
    """
    schema = CollectionSchema(exclude=['id'])
    data = schema.load_or_400(request.get_json())

    if 'tags' in data:
        data['tags'] = [tag['name'] for tag in data['tags']]

    collection = create_collection(**data)
    if not collection:
        return json_error_response(409, 'Error creating collection.')

    db.session.commit()

    schema = CollectionSchema()
    collection = schema.dump(collection)

    return json_response(201, collection)


@api('/collections/<int:id>/restore')
@login_required
@scopes_required()
def restore_collection(id):
    collection = Collection.query.get_or_404(id)

    if collection.state != 'deleted' or current_user != collection.creator:
        abort(404)

    _restore_collection(collection)
    db.session.commit()

    schema = CollectionSchema()
    collection = schema.dump(collection)

    return json_response(200, collection)


@api('/collections/<int:id>/records')
@permission_required('link', 'collection', 'id')
@scopes_required('collection.link')
def add_collection_record(id):
    collection = Collection.query.get_active_or_404(id)

    schema = RecordSchema(only=['id'])
    data = schema.load_or_400(request.get_json())

    record = Record.query.get_active_or_404(data['id'])
    return add_link(collection.records, record)


@api('/collections/<int:id>/groups')
@permission_required('link', 'collection', 'id')
@scopes_required('collection.link')
def add_collection_group(id):
    collection = Collection.query.get_active_or_404(id)

    schema = GroupSchema(only=['id'])
    data = schema.load_or_400(request.get_json())

    group = Group.query.get_active_or_404(data['id'])
    return add_link(collection.groups, group)


@api('/collections/<int:id>/roles/users')
@permission_required('permissions', 'collection', 'id')
@scopes_required('collection.permissions')
def add_collection_user_role(id):
    collection = Collection.query.get_active_or_404(id)

    schema = UserRoleSchema(only=['user.id', 'role.name'])
    data = schema.load_or_400(request.get_json())

    user = User.query.get_or_404(data['user']['id'])
    return add_role(user, collection, data['role']['name'])


@api('/collections/<int:id>/roles/groups')
@permission_required('permissions', 'collection', 'id')
@scopes_required('collection.permissions')
def add_collection_group_role(id):
    collection = Collection.query.get_active_or_404(id)

    schema = GroupRoleSchema(only=['group.id', 'role.name'])
    data = schema.load_or_400(request.get_json())

    group = Group.query.get_active_or_404(data['group']['id'])
    return add_role(group, collection, data['role']['name'])
