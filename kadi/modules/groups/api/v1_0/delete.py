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

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import json_response
from kadi.lib.resources.api import remove_link
from kadi.lib.resources.api import remove_role
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.groups.core import delete_group as _delete_group
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import permission_required
from kadi.modules.records.models import Record


api = partial(api.route, methods=["DELETE"])


@api("/groups/<int:id>")
@permission_required("delete", "group", "id")
@scopes_required("group.delete")
def delete_group(id):
    """Delete the group with the given ID.

    The groups will simply be marked as deleted. See :attr:`.Group.state`.

    :status 204: Group deleted.
    """
    group = Group.query.get_active_or_404(id)

    _delete_group(group)
    db.session.commit()

    return json_response(204)


@api("/groups/<int:group_id>/records/<int:record_id>")
@permission_required("link", "group", "group_id")
@scopes_required("group.link")
def remove_group_record(group_id, record_id):
    group = Group.query.get_active_or_404(group_id)
    record = Record.query.get_active_or_404(record_id)

    return remove_link(group.records, record)


@api("/groups/<int:group_id>/collections/<int:collection_id>")
@permission_required("link", "group", "group_id")
@scopes_required("group.link")
def remove_group_collection(group_id, collection_id):
    group = Group.query.get_active_or_404(group_id)
    collection = Collection.query.get_active_or_404(collection_id)

    return remove_link(group.collections, collection)


@api("/groups/<int:group_id>/members/<int:user_id>")
@permission_required("members", "group", "group_id")
@scopes_required("group.members")
def remove_group_member(group_id, user_id):
    group = Group.query.get_active_or_404(group_id)
    user = User.query.get_or_404(user_id)

    return remove_role(user, group)
