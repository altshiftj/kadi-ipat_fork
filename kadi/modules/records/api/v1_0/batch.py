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
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import json_response
from kadi.lib.db import update_object
from kadi.lib.revisions.core import create_revision
from kadi.lib.utils import find_dict_in_list
from kadi.modules.permissions.core import permission_required
from kadi.modules.records.files import delete_file as _delete_file
from kadi.modules.records.models import File
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import FileSchema


api = partial(api.route, methods=["POST"])


@api("/records/<int:id>/files/edit")
@permission_required("update", "record", "id")
@scopes_required("record.update")
def edit_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(
        many=True,
        only=["id", "name", "mimetype", "description"],
        partial=["name", "mimetype", "description"],
    )
    data = schema.load_or_400(request.get_json())

    ids = [file["id"] for file in data]
    files = record.active_files.filter(File.id.in_(ids))

    for file in files:
        file_data = find_dict_in_list(data, "id", str(file.id))
        update_object(file, **file_data)
        create_revision(file)

    db.session.commit()

    schema = FileSchema(many=True)
    files = schema.dump(files)

    return json_response(200, files)


@api("/records/<int:id>/files/delete")
@permission_required("update", "record", "id")
@scopes_required("record.update")
def delete_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(many=True, only=["id"])
    data = schema.load_or_400(request.get_json())

    ids = [file["id"] for file in data]
    files = record.active_files.filter(File.id.in_(ids))
    data = schema.dump(files)

    for file in files:
        _delete_file(file)

    db.session.commit()

    return json_response(200, data)
