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
from flask import current_app
from flask import request
from flask_login import current_user
from jinja2.filters import do_filesizeformat

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import json_response
from kadi.lib.resources.api import add_link
from kadi.lib.resources.api import add_role
from kadi.lib.tasks.models import Task
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.errors.utils import json_error_response
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.records.core import create_record
from kadi.modules.records.files import check_max_record_size
from kadi.modules.records.files import check_user_quota
from kadi.modules.records.models import Chunk
from kadi.modules.records.models import File
from kadi.modules.records.models import Record
from kadi.modules.records.models import RecordLink
from kadi.modules.records.schemas import FileSchema
from kadi.modules.records.schemas import RecordLinkSchema
from kadi.modules.records.schemas import RecordSchema
from kadi.modules.records.tasks import start_merge_chunks_task
from kadi.modules.records.tasks import start_package_files_task


api = partial(api.route, methods=["POST"])


@api("/records")
@permission_required("create", "record", None)
@scopes_required("record.create")
def new_record():
    """Create a new record.

    :reqjson string identifier: See :attr:`.Record.identifier`.
    :reqjson string title: See :attr:`.Record.title`.
    :reqjson string description: (optional) See :attr:`.Record.description`.
    :reqjson string visibility: (optional) See :attr:`.Record.visibility`.
    :reqjson array extras: (optional) See :attr:`.Record.extras`.
    :reqjson array tags: (optional) Array of strings.

    :status 201: Return the created record.
    :status 400: Invalid request object.
    :status 409: A conflict occured while trying to create the record.
    """
    schema = RecordSchema(exclude=["id"])
    data = schema.load_or_400(request.get_json())

    if "tags" in data:
        data["tags"] = [tag["name"] for tag in data["tags"]]

    record = create_record(**data)
    if not record:
        return json_error_response(409, "Error creating record.")

    db.session.commit()

    schema = RecordSchema()
    record = schema.dump(record)

    return json_response(201, record)


@api("/records/<int:id>/records")
@permission_required("link", "record", "id")
@scopes_required("record.link")
def add_record_link(id):
    record = Record.query.get_active_or_404(id)

    schema = RecordLinkSchema(only=["record_to.id", "name"])
    data = schema.load_or_400(request.get_json())

    linked_record = Record.query.get_active_or_404(data["record_to"]["id"])
    if linked_record == record:
        return json_error_response(400, "Cannot link record with itself.")

    if not has_permission(current_user, "link", "record", linked_record.id):
        return json_error_response(403, "No permission to link to other record.")

    record_link = RecordLink.create(
        name=data["name"], record_from=record, record_to=linked_record,
    )
    db.session.commit()

    schema = RecordLinkSchema()
    record_link = schema.dump(record_link)

    return json_response(201, record_link)


@api("/records/<int:id>/collections")
@permission_required("link", "record", "id")
@scopes_required("record.link")
def add_record_collection(id):
    record = Record.query.get_active_or_404(id)

    schema = CollectionSchema(only=["id"])
    data = schema.load_or_400(request.get_json())

    collection = Collection.query.get_active_or_404(data["id"])
    return add_link(record.collections, collection)


@api("/records/<int:id>/groups")
@permission_required("link", "record", "id")
@scopes_required("record.link")
def add_record_group(id):
    record = Record.query.get_active_or_404(id)

    schema = GroupSchema(only=["id"])
    data = schema.load_or_400(request.get_json())

    group = Group.query.get_active_or_404(data["id"])
    return add_link(record.groups, group)


@api("/records/<int:id>/roles/users")
@permission_required("permissions", "record", "id")
@scopes_required("record.permissions")
def add_record_user_role(id):
    record = Record.query.get_active_or_404(id)

    schema = UserRoleSchema(only=["user.id", "role.name"])
    data = schema.load_or_400(request.get_json())

    user = User.query.get_or_404(data["user"]["id"])
    return add_role(user, record, data["role"]["name"])


@api("/records/<int:id>/roles/groups")
@permission_required("permissions", "record", "id")
@scopes_required("record.permissions")
def add_record_group_role(id):
    record = Record.query.get_active_or_404(id)

    schema = GroupRoleSchema(only=["group.id", "role.name"])
    data = schema.load_or_400(request.get_json())

    group = Group.query.get_active_or_404(data["group"]["id"])
    return add_role(group, record, data["role"]["name"])


@api("/records/<int:id>/files/download")
@permission_required("read", "record", "id")
@scopes_required("record.read")
def download_record_files(id):
    record = Record.query.get_active_or_404(id)

    task = Task.query.filter(
        Task.name == "kadi.records.package_files",
        Task.creator == current_user,
        Task.state.in_(["pending", "running"]),
    ).first()

    if task:
        return json_error_response(
            429, description="A packaging task is already running."
        )

    schema = FileSchema(many=True, only=["id"])
    data = schema.load_or_400(request.get_json())
    ids = [file["id"] for file in data]

    task = start_package_files_task(record, ids, current_user)

    if not task:
        return json_error_response(503, description="Error starting packaging task.")

    return json_response(202)


@api("/records/<int:id>/files")
@permission_required("update", "record", "id")
@scopes_required("record.update")
def new_file(id):
    record = Record.query.get_active_or_404(id)
    schema = FileSchema(exclude=["id"])
    data = schema.load_or_400(request.get_json())

    max_filesize = current_app.config["MAX_FILESIZE"]
    if max_filesize is not None and data["size"] > max_filesize:
        return json_error_response(
            413,
            description=(
                "Maximum file size exceeded ({}).".format(
                    do_filesizeformat(max_filesize)
                )
            ),
        )

    if not check_max_record_size(record, data["size"]):
        max_recordsize = current_app.config["MAX_RECORDSIZE"]
        return json_error_response(
            413,
            description=(
                "Maximum record size exceeded ({}).".format(
                    do_filesizeformat(max_recordsize)
                )
            ),
        )

    if not check_user_quota(current_user, data["size"]):
        user_quota = current_app.config["MAX_USER_STORAGE"]
        return json_error_response(
            413,
            description=(
                "Maximum user quota exceeded ({}).".format(
                    do_filesizeformat(user_quota)
                )
            ),
        )

    file = File.create(**data, creator=current_user, record=record, state="uploading")

    db.session.commit()

    schema = FileSchema(exclude=["_actions", "_links"])
    data = {
        "file": schema.dump(file),
        "upload": {
            "upload": url_for("api.upload_file", record_id=record.id, file_id=file.id),
            "finish": url_for(
                "api.finish_upload", record_id=record.id, file_id=file.id
            ),
            "status": url_for(
                "api.get_upload_status", record_id=record.id, file_id=file.id
            ),
            "chunk_size": current_app.config["FILE_CHUNKSIZE"],
            "chunk_count": file.chunk_count,
        },
    }

    return json_response(200, data)


@api("/records/<int:record_id>/files/<uuid:file_id>")
@permission_required("update", "record", "record_id")
@scopes_required("record.update")
def finish_upload(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_or_404(file_id)

    if (
        file.record != record
        or file.state != "uploading"
        or file.storage_type != "local"
    ):
        abort(404)

    if file.active_chunks.count() != file.chunk_count:
        return json_error_response(
            400, description="Number of chunks does not match expected chunk count."
        )

    total_chunksize = file.active_chunks.with_entities(db.func.sum(Chunk.size)).scalar()

    if total_chunksize != file.size:
        return json_error_response(
            400, description="Total chunk size does not match file size."
        )

    file.state = "processing"
    db.session.commit()

    # Now that the file is being processed (and counts towards the total), we need to
    # check again if the configured maximum sizes are not exceeded.
    if not check_max_record_size(record):
        file.state = "uploading"
        db.session.commit()

        max_recordsize = current_app.config["MAX_RECORDSIZE"]
        return json_error_response(
            413,
            description=(
                "Maximum record size exceeded ({}).".format(
                    do_filesizeformat(max_recordsize)
                )
            ),
        )

    if not check_user_quota(current_user):
        file.state = "uploading"
        db.session.commit()

        user_quota = current_app.config["MAX_USER_STORAGE"]
        return json_error_response(
            413,
            description=(
                "Maximum user quota exceeded ({}).".format(
                    do_filesizeformat(user_quota)
                )
            ),
        )

    task = start_merge_chunks_task(file, current_user)

    if not task:
        file.state = "uploading"
        db.session.commit()

        return json_error_response(
            503, description="Error starting file processing task."
        )

    return json_response(202)
