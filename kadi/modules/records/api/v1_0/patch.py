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

from flask import abort
from flask import request

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import json_response
from kadi.lib.api.core import scopes_required
from kadi.lib.resources.api import change_role
from kadi.modules.accounts.models import User
from kadi.modules.errors.utils import json_error_response
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.records.core import update_record
from kadi.modules.records.files import update_file
from kadi.modules.records.models import File
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import FileSchema
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=["PATCH"])


@api("/records/<int:id>")
@permission_required("update", "record", "id")
@scopes_required("record.update")
def edit_record(id):
    """Update an existing record.

    :reqjson string identifier: (optional) See :attr:`.Record.identifier`.
    :reqjson string title: (optional) See :attr:`.Record.title`.
    :reqjson string type: (optional) See :attr:`.Record.type`.
    :reqjson string description: (optional) See :attr:`.Record.description`.
    :reqjson string visibility: (optional) See :attr:`.Record.visibility`.
    :reqjson array extras: (optional) See :attr:`.Record.extras`.
    :reqjson array tags: (optional) Array of strings.

    :status 201: Return the updated record.
    :status 400: Invalid request object.
    :status 409: A conflict occured while trying to update the record.
    """
    record = Record.query.get_active_or_404(id)

    schema = RecordSchema(previous_record=record, exclude=["id"], partial=True)
    data = schema.load_or_400(request.get_json())

    if "tags" in data:
        data["tags"] = [tag["name"] for tag in data["tags"]]

    if not update_record(record, **data):
        return json_error_response(409, description="Error updating record.")

    db.session.commit()

    schema = RecordSchema()
    record = schema.dump(record)

    return json_response(200, record)


@api("/records/<int:record_id>/roles/users/<int:user_id>")
@permission_required("permissions", "record", "record_id")
@scopes_required("record.permissions")
def change_record_user_role(record_id, user_id):
    record = Record.query.get_active_or_404(record_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=["role.name"])
    data = schema.load_or_400(request.get_json())

    return change_role(user, record, data["role"]["name"])


@api("/records/<int:record_id>/roles/groups/<int:group_id>")
@permission_required("permissions", "record", "record_id")
@scopes_required("record.permissions")
def change_record_group_role(record_id, group_id):
    record = Record.query.get_active_or_404(record_id)
    group = Group.query.get_active_or_404(group_id)

    schema = GroupRoleSchema(only=["role.name"])
    data = schema.load_or_400(request.get_json())

    return change_role(group, record, data["role"]["name"])


@api("/records/<int:record_id>/files/<uuid:file_id>")
@permission_required("update", "record", "record_id")
@scopes_required("record.update")
def edit_file_metadata(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    schema = FileSchema(previous_file=file, only=["name", "mimetype"], partial=True)
    data = schema.load_or_400(request.get_json())

    if not update_file(file, **data):
        return json_error_response(409, description="Error updating file.")

    db.session.commit()

    schema = FileSchema()
    file = schema.dump(file)

    return json_response(200, file)
