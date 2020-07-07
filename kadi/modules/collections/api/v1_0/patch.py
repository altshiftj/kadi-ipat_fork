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
from kadi.modules.collections.core import update_collection
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.errors.utils import json_error_response
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema
from kadi.modules.permissions.schemas import UserRoleSchema


api = partial(api.route, methods=["PATCH"])


@api("/collections/<int:id>")
@permission_required("update", "collection", "id")
@scopes_required("collection.update")
def edit_collection(id):
    """Update an existing collection.

    :reqjson string identifier: (optional) See :attr:`.Collection.identifier`.
    :reqjson string title: (optional) See :attr:`.Collection.title`.
    :reqjson string description: (optional) See :attr:`.Collection.description`.
    :reqjson string visibility: (optional) See :attr:`.Collection.visibility`.
    :reqjson array tags: (optional) Array of strings.

    :status 201: Return the updated collection.
    :status 400: Invalid request object.
    :status 409: A conflict occured while trying to update the collection.
    """
    collection = Collection.query.get_active_or_404(id)

    schema = CollectionSchema(
        previous_collection=collection, exclude=["id"], partial=True
    )
    data = schema.load_or_400(request.get_json())

    if "tags" in data:
        data["tags"] = [tag["name"] for tag in data["tags"]]

    if not update_collection(collection, **data):
        return json_error_response(409, description="Error updating collection.")

    db.session.commit()

    schema = CollectionSchema()
    collection = schema.dump(collection)

    return json_response(200, collection)


@api("/collections/<int:collection_id>/roles/users/<int:user_id>")
@permission_required("permissions", "collection", "collection_id")
@scopes_required("collection.permissions")
def change_collection_user_role(collection_id, user_id):
    collection = Collection.query.get_active_or_404(collection_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=["role.name"])
    data = schema.load_or_400(request.get_json())

    return change_role(user, collection, data["role"]["name"])


@api("/collections/<int:collection_id>/roles/groups/<int:group_id>")
@permission_required("permissions", "collection", "collection_id")
@scopes_required("collection.permissions")
def change_collection_group_role(collection_id, group_id):
    collection = Collection.query.get_active_or_404(collection_id)
    group = Group.query.get_active_or_404(group_id)

    schema = GroupRoleSchema(only=["role.name"])
    data = schema.load_or_400(request.get_json())

    return change_role(group, collection, data["role"]["name"])
