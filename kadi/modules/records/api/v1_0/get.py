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
from flask_login import login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.core import json_response
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import create_pagination_data
from kadi.lib.plugins.schemas import CalculationToolSchema
from kadi.lib.plugins.utils import get_calculation_tools as _get_calculation_tools
from kadi.lib.resources.utils import get_linked_resources
from kadi.lib.revisions.models import Revision
from kadi.lib.revisions.schemas import ObjectRevisionSchema
from kadi.lib.tasks.models import Task
from kadi.lib.tasks.schemas import TaskSchema
from kadi.lib.web import download_string
from kadi.lib.web import paginated_request_data
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.permissions.utils import get_group_roles
from kadi.modules.permissions.utils import get_object_roles
from kadi.modules.permissions.utils import get_user_roles
from kadi.modules.records.core import search_records
from kadi.modules.records.extras import parse_extra_search_queries
from kadi.modules.records.files import download_file as _download_file
from kadi.modules.records.files import (
    download_temporary_file as _download_temporary_file,
)
from kadi.modules.records.files import get_archive_contents
from kadi.modules.records.files import get_preview_type
from kadi.modules.records.files import get_text_contents
from kadi.modules.records.files import preview_file as _preview_file
from kadi.modules.records.models import File
from kadi.modules.records.models import Record
from kadi.modules.records.models import RecordLink
from kadi.modules.records.models import TemporaryFile
from kadi.modules.records.models import Upload
from kadi.modules.records.schemas import FileSchema
from kadi.modules.records.schemas import RecordLinkSchema
from kadi.modules.records.schemas import RecordSchema
from kadi.modules.records.schemas import UploadSchema
from kadi.modules.records.utils import get_export_data


api = partial(api.route, methods=["GET"])


@api("/records")
@login_required
@scopes_required("record.read")
def get_records():
    """Search and filter for records.

    This endpoint supports pagination.

    :query query: (optional) A search query.
    :query extras: (optional) A list of encoded dictionaries to specify the search
        within the extra metadata.
    :query sort: (optional) Order of the results, one of ``"_score"``,
        ``"last_modified"``, ``"-last_modified"``, ``"created_at"``, ``"-created_at"``,
        ``"title"``, ``"-title"``, ``"identifier"`` or ``"-identifier"``. Defaults to
        ``"_score"`` if a query is given and to ``"-last_modified"`` otherwise.
    :query tag: (optional) Tags to filter for. Can be specified more than once in which
        case all given tags are filtered using an *OR* operation.
    :query mimetype: (optional) MIME types to filter for. Can be specified more than
        once in which case all given MIME types are filtered using an *OR* operation.
    :status 200: Return the search results.
    """
    page, per_page = paginated_request_data(page_max=100)

    query = request.args.get("query", "")
    sort = request.args.get("sort", "_score")
    tags = request.args.getlist("tag")
    mimetypes = request.args.getlist("mimetype")

    extras = parse_extra_search_queries(request.args.get("extras", "[]"))

    records, total_records = search_records(
        query,
        extras=extras,
        sort=sort,
        tags=tags,
        mimetypes=mimetypes,
        page=page,
        per_page=per_page,
    )

    data = create_pagination_data(
        total_records,
        page,
        per_page,
        "api.get_records",
        query=query,
        sort=sort,
        tag=tags,
        mimetype=mimetypes,
        extras=extras,
    )

    schema = RecordSchema(many=True)
    records = schema.dump(records)

    data["items"] = records
    data["_links"] = {"roles": url_for("api.get_record_roles")}
    data["_actions"] = {"new_record": url_for("api.new_record")}

    return json_response(200, data)


@api("/records/<int:id>")
@permission_required("read", "record", "id")
@scopes_required("record.read")
def get_record(id):
    """Get the record with the given ID.

    :status 200: Return the record.
    """
    record = Record.query.get_active_or_404(id)

    schema = RecordSchema()
    record = schema.dump(record)

    return json_response(200, record)


@api("/records/identifier/<identifier:identifier>")
@login_required
@scopes_required("record.read")
def get_record_by_identifier(identifier):
    record = Record.query.filter_by(
        identifier=identifier, state="active"
    ).first_or_404()

    if not has_permission(current_user, "read", "record", object_id=record.id):
        abort(403)

    schema = RecordSchema()
    record = schema.dump(record)

    return json_response(200, record)


@api("/records/roles")
@login_required
def get_record_roles():
    roles = get_object_roles("record")
    return json_response(200, roles)


@api("/records/<int:id>/export/<export_type>")
@permission_required("read", "record", "id")
@scopes_required("record.read")
def download_record_export(id, export_type):
    record = Record.query.get_active_or_404(id)
    data = get_export_data(record, export_type)

    if export_type == "json":
        filename = record.identifier + ".json"
        mimetype = "application/json"
    else:
        abort(404)

    return download_string(data, filename, mimetype)


@api("/records/<int:id>/records")
@permission_required("read", "record", "id")
@scopes_required("record.read")
def get_record_links(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    direction = request.args.get("direction", "to")

    filter_query = (
        get_permitted_objects(current_user, "read", "record")
        .active()
        .with_entities(Record.id)
    )

    linkable = request.args.get("linkable", False, type=bool)
    if linkable:
        filter_query = (
            get_permitted_objects(current_user, "link", "record")
            .with_entities(Record.id)
            .intersect(filter_query)
        )

    # Records linked to from the current record.
    if direction == "to":
        record_links = record.links_to.filter(RecordLink.record_to_id.in_(filter_query))
    # Records that link to the current record.
    else:
        record_links = record.linked_from.filter(
            RecordLink.record_from_id.in_(filter_query)
        )

    record_links = record_links.order_by(RecordLink.created_at.desc()).paginate(
        page, per_page, False
    )

    data = create_pagination_data(
        record_links.total,
        page,
        per_page,
        "api.get_record_links",
        id=record.id,
        direction=direction,
    )

    schema = RecordLinkSchema(many=True)
    record_links = schema.dump(record_links.items)
    data["items"] = record_links

    return json_response(200, data)


@api("/records/<int:record_id>/records/<int:link_id>")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def get_record_link(record_id, link_id):
    record = Record.query.get_active_or_404(record_id)
    record_link = RecordLink.query.get_or_404(link_id)

    if record.id != record_link.record_from_id:
        abort(404)

    if not has_permission(
        current_user, "read", "record", object_id=record_link.record_to_id
    ):
        abort(403)

    schema = RecordLinkSchema()
    record_link = schema.dump(record_link)

    return json_response(200, record_link)


@api("/records/<int:id>/collections")
@permission_required("read", "record", "id")
@scopes_required("record.read", "collection.read")
def get_record_collections(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    linkable = request.args.get("linkable", False, type=bool)

    paginated_collections = get_linked_resources(
        Collection, record.collections, linkable_only=linkable
    ).paginate(page, per_page, False)

    data = create_pagination_data(
        paginated_collections.total,
        page,
        per_page,
        "api.get_record_collections",
        id=record.id,
    )

    schema = CollectionSchema(many=True, linked_record=record)
    collections = schema.dump(paginated_collections.items)
    data["items"] = collections

    return json_response(200, data)


@api("/records/<int:id>/groups")
@permission_required("read", "record", "id")
@scopes_required("record.read", "group.read")
def get_record_groups(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    linkable = request.args.get("linkable", False, type=bool)

    paginated_groups = get_linked_resources(
        Group, record.groups, linkable_only=linkable
    ).paginate(page, per_page, False)

    data = create_pagination_data(
        paginated_groups.total, page, per_page, "api.get_record_groups", id=record.id
    )

    schema = GroupSchema(many=True, linked_record=record)
    groups = schema.dump(paginated_groups.items)
    data["items"] = groups

    return json_response(200, data)


@api("/records/<int:id>/roles/users")
@permission_required("read", "record", "id")
@scopes_required("record.read", "user.read")
def get_record_user_roles(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    paginated_user_roles = (
        get_user_roles("record", object_id=id)
        .filter(User.id != record.creator.id)
        .order_by(User.id)
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_user_roles.total,
        page,
        per_page,
        "api.get_record_user_roles",
        id=record.id,
    )

    schema = UserRoleSchema(obj=record)
    user_roles = schema.dump_from_iterable(paginated_user_roles.items)
    data["items"] = user_roles

    return json_response(200, data)


@api("/records/<int:id>/roles/groups")
@permission_required("read", "record", "id")
@scopes_required("record.read", "group.read")
def get_record_group_roles(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    group_ids = get_permitted_objects(current_user, "read", "group").with_entities(
        Group.id
    )

    # Already filtered for active groups.
    paginated_group_roles = (
        get_group_roles("record", object_id=id)
        .filter(Group.id.in_(group_ids))
        .order_by(Group.id)
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_group_roles.total,
        page,
        per_page,
        "api.get_record_group_roles",
        id=record.id,
    )

    schema = GroupRoleSchema(obj=record)
    group_roles = schema.dump_from_iterable(paginated_group_roles.items)
    data["items"] = group_roles

    return json_response(200, data)


@api("/records/<int:id>/tools")
@permission_required("update", "record", "id")
@scopes_required("record.update")
def get_calculation_tools(id):
    Record.query.get_active_or_404(id)
    tools = _get_calculation_tools()

    schema = CalculationToolSchema(many=True)
    tools = schema.dump(tools)

    return json_response(200, tools)


@api("/records/<int:id>/tools/tasks")
@permission_required("update", "record", "id")
@scopes_required("record.update")
def get_calculation_tasks(id):
    record = Record.query.get_active_or_404(id)
    tasks = Task.query.filter(
        Task.name == "kadi.plugins.run_calculation",
        Task.creator == current_user,
        Task.state == "success",
        Task.arguments["args"][1].astext == str(record.id),
    ).order_by(Task.created_at.desc())

    schema = TaskSchema(many=True, exclude=["creator"])
    tasks = schema.dump(tasks)

    return json_response(200, tasks)


@api("/records/<int:id>/revisions")
@permission_required("read", "record", "id")
@scopes_required("record.read")
def get_record_revisions(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    revisions = (
        record.revisions.join(Revision)
        .order_by(Revision.timestamp.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        revisions.total, page, per_page, "api.get_record_revisions", id=record.id
    )

    schema = ObjectRevisionSchema(
        many=True,
        schema=RecordSchema,
        api_endpoint="api.get_record_revision",
        view_endpoint="records.view_record_revision",
        endpoint_args={"record_id": record.id},
    )
    revisions = schema.dump(revisions.items)
    data["items"] = revisions

    return json_response(200, data)


@api("/records/<int:record_id>/revisions/<int:revision_id>")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def get_record_revision(record_id, revision_id):
    record = Record.query.get_active_or_404(record_id)
    revision = Record._revision_class.query.get_or_404(revision_id)

    if record.id != revision.record_id:
        abort(404)

    schema = ObjectRevisionSchema(
        schema=RecordSchema,
        api_endpoint="api.get_record_revision",
        view_endpoint="records.view_record_revision",
        endpoint_args={"record_id": record.id},
    )
    revision = schema.dump(revision)

    return json_response(200, revision)


@api("/records/<int:id>/files")
@permission_required("read", "record", "id")
@scopes_required("record.read")
def get_files(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    filter = request.args.get("filter", "").strip()

    paginated_files = (
        record.active_files.filter(File.name.ilike(f"%{filter}%"))
        .order_by(File.last_modified.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_files.total,
        page,
        per_page,
        "api.get_files",
        id=record.id,
        filter=filter,
    )

    schema = FileSchema(many=True)
    files = schema.dump(paginated_files.items)

    data["items"] = files
    data["_actions"] = {"new_upload": url_for("api.new_upload", id=record.id)}

    return json_response(200, data)


@api("/records/<int:record_id>/files/<uuid:file_id>")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def get_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    schema = FileSchema()
    file = schema.dump(file)

    return json_response(200, file)


@api("/records/<int:record_id>/files/name/<path:filename>")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def get_file_by_name(record_id, filename):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.filter_by(name=filename, state="active").first_or_404()

    if file.record != record:
        abort(404)

    schema = FileSchema()
    file = schema.dump(file)

    return json_response(200, file)


@api("/records/<int:record_id>/files/<uuid:file_id>/preview")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def get_file_preview(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    preview_type = get_preview_type(file)
    if preview_type is None:
        abort(404)

    data = {"type": preview_type}
    if preview_type == "archive":
        data["data"] = get_archive_contents(file)
    elif preview_type in ["image", "pdf"]:
        data["data"] = url_for("api.preview_file", record_id=record.id, file_id=file.id)
    # We found textual data as a fallback.
    else:
        data["data"] = get_text_contents(file, encoding=preview_type.split(";")[1])

    return json_response(200, data)


@api("/records/<int:record_id>/files/<uuid:file_id>/preview/file")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def preview_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    preview_type = get_preview_type(file, use_fallback=False)
    if preview_type in ["image", "pdf"]:
        return _preview_file(file)

    abort(404)


@api("/records/<int:record_id>/files/<uuid:file_id>/download")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def download_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    return _download_file(file)


@api("/records/<int:record_id>/temporary_files/<uuid:temporary_file_id>")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def download_temporary_file(record_id, temporary_file_id):
    record = Record.query.get_active_or_404(record_id)
    temporary_file = TemporaryFile.query.get_active_or_404(temporary_file_id)

    if temporary_file.record != record:
        abort(404)

    return _download_temporary_file(temporary_file)


@api("/records/<int:id>/files/revisions")
@permission_required("read", "record", "id")
@scopes_required("record.read")
def get_file_revisions(id):
    record = Record.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    revisions = (
        File._revision_class.query.join(File)
        .join(Revision)
        .filter(File.record_id == record.id)
        .order_by(Revision.timestamp.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        revisions.total, page, per_page, "api.get_file_revisions", id=record.id
    )

    schema = ObjectRevisionSchema(
        many=True,
        schema=FileSchema,
        api_endpoint="api.get_file_revision",
        view_endpoint="records.view_file_revision",
        endpoint_args={"record_id": record.id},
    )
    revisions = schema.dump(revisions.items)
    data["items"] = revisions

    return json_response(200, data)


@api("/records/<int:record_id>/files/revisions/<int:revision_id>")
@permission_required("read", "record", "record_id")
@scopes_required("record.read")
def get_file_revision(record_id, revision_id):
    record = Record.query.get_active_or_404(record_id)
    revision = File._revision_class.query.get_or_404(revision_id)

    if record.id != revision.file.record_id:
        abort(404)

    view_file_url = None
    file = File.query.get(revision.file.id)

    if file.state == "active":
        view_file_url = url_for(
            "records.view_file", record_id=record.id, file_id=file.id, _external=True
        )

    schema = ObjectRevisionSchema(
        schema=FileSchema,
        api_endpoint="api.get_file_revision",
        view_endpoint="records.view_file_revision",
        endpoint_args={"record_id": record.id},
        view_object_url=view_file_url,
    )
    revision = schema.dump(revision)

    return json_response(200, revision)


@api("/records/<int:id>/uploads")
@permission_required("update", "record", "id")
@scopes_required("record.update")
def get_uploads(id):
    record = Record.query.get_active_or_404(id)
    uploads = current_user.uploads.filter(
        Upload.record_id == record.id, Upload.state != "inactive"
    ).order_by(Upload.created_at)

    schema = UploadSchema(many=True)
    data = {
        "items": schema.dump(uploads),
        "_meta": {"chunk_size": current_app.config["UPLOAD_CHUNK_SIZE"]},
    }

    return json_response(200, data)


@api("/records/<int:record_id>/uploads/<uuid:upload_id>")
@permission_required("update", "record", "record_id")
@scopes_required("record.update")
def get_upload_status(record_id, upload_id):
    record = Record.query.get_active_or_404(record_id)
    upload = Upload.query.get_or_404(upload_id)

    if upload.record != record or upload.creator != current_user:
        abort(404)

    schema = UploadSchema()
    upload_data = schema.dump(upload)

    if upload.state != "active":
        task = Task.query.filter(
            Task.name == "kadi.records.merge_chunks",
            Task.arguments["args"][0].astext == str(upload.id),
        ).first()

        # If no task exists, the upload never got finished.
        if task is None:
            abort(404)

        if task.state in ["pending", "running"]:
            upload_data["_meta"] = {"progress": task.progress}
        elif task.state == "failure":
            upload_data["_meta"] = {"error": task.result["error"]}
        elif task.state == "success":
            file = File.query.get(task.result["file"])
            schema = FileSchema()
            upload_data["_meta"] = {"file": schema.dump(file)}

    return json_response(200, upload_data)
