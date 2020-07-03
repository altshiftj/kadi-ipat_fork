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
import json

from flask import abort
from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask_login import current_user
from flask_login import login_required

from .blueprint import bp
from .core import create_record
from .core import delete_record as _delete_record
from .core import search_records
from .core import update_record
from .extras import parse_extra_formdata
from .files import delete_file as _delete_file
from .forms import AddPermissionsForm
from .forms import EditFileForm
from .forms import EditRecordForm
from .forms import LinkRecordForm
from .forms import LinkResourcesForm
from .forms import NewRecordForm
from .models import File
from .models import Record
from .models import RecordLink
from .utils import get_export_data
from kadi.ext.db import db
from kadi.lib.db import update_object
from kadi.lib.forms import field_to_dict
from kadi.lib.plugins.tasks import start_run_calculation_task
from kadi.lib.plugins.utils import get_calculation_tools
from kadi.lib.plugins.utils import parse_calculation_args
from kadi.lib.resources.views import add_links
from kadi.lib.resources.views import add_roles
from kadi.lib.resources.views import copy_roles
from kadi.lib.revisions.core import create_revision
from kadi.lib.tags.models import Tag
from kadi.lib.tasks.models import Task
from kadi.lib.utils import create_pagination
from kadi.lib.web import paginated_request_data
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.core import permission_required
from kadi.modules.templates.models import Template


@bp.route("")
@login_required
def records():
    """Record overview page.

    Allows users to search and filter for records or create new ones.
    """
    page, per_page = paginated_request_data(page_max=100)

    query = request.args.get("query", "")
    sort = request.args.get("sort", "_score")
    tags = request.args.getlist("tag")
    tag_limit = request.args.get("tag_limit", 25, type=int)
    mimetypes = request.args.getlist("mimetype")
    mimetype_limit = request.args.get("mimetype_limit", 25, type=int)

    try:
        extras_json = request.args.get("extras", "[]")
        extras = json.loads(extras_json)
    except json.decoder.JSONDecodeError:
        extras_json = "[]"
        extras = []

    query_params = {
        "page": page,
        "per_page": per_page,
        "query": query,
        "sort": sort,
        "tag": tags,
        "tag_limit": tag_limit,
        "mimetype": mimetypes,
        "mimetype_limit": mimetype_limit,
        "extras": extras_json,
    }

    records_query = get_permitted_objects(current_user, "read", "record").active()

    search_results, total_records = search_records(
        query,
        extras=extras,
        sort=sort,
        tags=tags,
        mimetypes=mimetypes,
        page=page,
        per_page=per_page,
        records_query=records_query,
        highlight=True,
    )
    pagination = create_pagination(total_records, page, per_page)

    tags = (
        records_query.join(Record.tags)
        .filter(Record.state == "active")
        .order_by(Tag.name)
        .with_entities(Tag.name)
        .distinct()
    )

    total_tags = tags.count()

    if tag_limit > 0:
        tags = tags.limit(tag_limit)
    else:
        tag_limit = 0

    tags = [tag[0] for tag in tags]

    mimetypes = (
        records_query.join(Record.files)
        .filter(File.state == "active")
        .order_by(File.mimetype)
        .with_entities(File.mimetype)
        .distinct()
    )

    total_mimetypes = mimetypes.count()

    if mimetype_limit > 0:
        mimetypes = mimetypes.limit(mimetype_limit)
    else:
        mimetype_limit = 0

    mimetypes = [mimetype[0] for mimetype in mimetypes]

    return render_template(
        "records/records.html",
        title="Records",
        records=search_results,
        total_records=total_records,
        mimetypes=mimetypes,
        total_mimetypes=total_mimetypes,
        tags=tags,
        total_tags=total_tags,
        pagination=pagination,
        query_params=query_params,
        js_resources={
            "new_record_endpoint": url_for("records.new_record"),
            "extras_search_enabled": bool(extras),
        },
    )


@bp.route("/new", methods=["GET", "POST"])
@permission_required("create", "record", None)
def new_record():
    """Page to create a new record."""
    copied_record = None
    linked_collection = None
    record_template = None
    extra_metadata = []

    if request.method == "GET":
        # Directly link a record with a collection.
        linked_collection_id = request.args.get("collection", None, type=int)
        if linked_collection_id is not None:
            linked_collection = Collection.query.get(linked_collection_id)

        # Copy a record's metadata.
        copied_record_id = request.args.get("record", None, type=int)
        if copied_record_id is not None:
            copied_record = Record.query.get(copied_record_id)
            if copied_record is not None and has_permission(
                current_user, "read", "record", copied_record.id
            ):
                extra_metadata = copied_record.extras

        # Use a record template.
        record_template_id = request.args.get("template", None, type=int)
        if record_template_id is not None:
            record_template = Template.query.get(record_template_id)
            if (
                record_template is not None
                and record_template.type == "record"
                and has_permission(current_user, "read", "template", record_template.id)
            ):
                extra_metadata = record_template.data.get("extras", [])

    form = NewRecordForm(
        record=copied_record, collection=linked_collection, template=record_template
    )

    if request.method == "POST":
        parsed_extras = parse_extra_formdata()
        extra_metadata = parsed_extras.formdata

        if form.validate() and parsed_extras.is_valid:
            record = create_record(
                identifier=form.identifier.data,
                title=form.title.data,
                type=form.type.data,
                description=form.description.data,
                visibility=form.visibility.data,
                extras=parsed_extras.values,
                tags=form.tags.data,
            )

            if record:
                add_links(Collection, record.collections, form.linked_collections.data)
                copy_roles(record, form.copy_permission.data)
                db.session.commit()

                flash("Record created successfully.", "success")
                return redirect(url_for("records.manage_files", id=record.id))

        flash("Error creating record.", "danger")

    return render_template(
        "records/new_record.html",
        title="New record",
        form=form,
        js_resources={
            "extras": extra_metadata,
            "title_field": field_to_dict(form.title),
        },
    )


@bp.route("/<int:id>/edit", methods=["GET", "POST"])
@permission_required("update", "record", "id")
def edit_record(id):
    """Page to edit an existing record with the given ID.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)
    form = EditRecordForm(record)
    extra_metadata = record.extras

    if request.method == "POST":
        parsed_extras = parse_extra_formdata()
        extra_metadata = parsed_extras.formdata

        if form.validate() and parsed_extras.is_valid:
            if update_record(
                record,
                identifier=form.identifier.data,
                title=form.title.data,
                type=form.type.data,
                description=form.description.data,
                visibility=form.visibility.data,
                extras=parsed_extras.values,
                tags=form.tags.data,
            ):
                db.session.commit()

                flash("Changes saved successfully.", "success")
                return redirect(url_for("records.view_record", id=record.id))

        flash("Error editing record.", "danger")

    return render_template(
        "records/edit_record.html",
        title="Edit",
        form=form,
        record=record,
        js_resources={
            "extras": extra_metadata,
            "title_field": field_to_dict(form.title),
        },
    )


@bp.route("/<int:id>")
@permission_required("read", "record", "id")
def view_record(id):
    """Page to view the record with the given ID.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)
    return render_template(
        "records/view_record.html",
        record=record,
        js_resources={
            "identifier": record.identifier,
            "extras": record.extras,
            "download_files_endpoint": url_for(
                "api.download_record_files", id=record.id
            ),
            "get_files_endpoint": url_for(
                "api.get_files", id=record.id, _internal=True
            ),
            "new_template_endpoint": url_for("api.new_template"),
        },
    )


@bp.route("/<int:id>/export/<export_type>")
@permission_required("read", "record", "id")
def export_record(id, export_type):
    """Page to view the exported data of a record with the given ID.

    :param id: The ID of the record.
    :param export_type: The export format. See
        :func:`kadi.modules.records.core.get_export_data`.
    """
    record = Record.query.get_active_or_404(id)

    if export_type == "json":
        title = "JSON Export"
    else:
        abort(404)

    data = get_export_data(record, export_type)

    return render_template(
        "records/export_record.html",
        title=title,
        record=record,
        export_type=export_type,
        data=data,
    )


@bp.route("/<int:id>/links", methods=["GET", "POST"])
@permission_required("link", "record", "id")
def manage_links(id):
    """Page to link the record with the given ID to other resources.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)

    record_form = LinkRecordForm()
    resources_form = LinkResourcesForm()

    tab = request.args.get("tab", "records")
    if request.method == "POST":
        if tab == "records":
            if record_form.validate():
                linked_record = Record.query.get(record_form.record.data)
                if (
                    linked_record is not None
                    and linked_record != record
                    and has_permission(current_user, "link", "record", linked_record.id)
                ):
                    RecordLink.create(
                        name=record_form.name.data,
                        record_from=record,
                        record_to=linked_record,
                    )
                    db.session.commit()
                    flash("Changes saved successfully.", "success")

                # Simply redirecting to clear the form works here.
                return redirect(
                    url_for("records.manage_links", id=record.id, tab="records")
                )

        elif resources_form.validate():
            add_links(Group, record.groups, resources_form.groups.data)
            add_links(Collection, record.collections, resources_form.collections.data)
            db.session.commit()
            flash("Changes saved successfully.", "success")

    return render_template(
        "records/manage_links.html",
        title="Links",
        record_form=record_form,
        resources_form=resources_form,
        tab=tab,
        record=record,
    )


@bp.route("/<int:id>/permissions", methods=["GET", "POST"])
@permission_required("permissions", "record", "id")
def manage_permissions(id):
    """Page to manage access permissions of the record with the given ID.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)

    form = AddPermissionsForm()
    if form.validate_on_submit():
        add_roles(User, form.users.data, record, form.role.data)
        add_roles(Group, form.groups.data, record, form.role.data)
        db.session.commit()
        flash("Changes saved successfully.", "success")

    return render_template(
        "records/manage_permissions.html",
        title="Permissions",
        form=form,
        record=record,
        js_resources={"get_record_roles_endpoint": url_for("api.get_record_roles")},
    )


@bp.route("/<int:id>/files")
@permission_required("update", "record", "id")
def manage_files(id):
    """Page to manage the files of the record with the given ID.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)
    return render_template(
        "records/manage_files.html",
        title="Files",
        record=record,
        js_resources={
            "get_files_endpoint": url_for(
                "api.get_files", id=record.id, _internal=True
            ),
            "new_file_endpoint": url_for("api.new_file", id=record.id),
            "edit_files_endpoint": url_for("api.edit_files", id=record.id),
            "delete_files_endpoint": url_for("api.delete_files", id=record.id),
        },
    )


@bp.route("/<int:id>/tools", methods=["GET", "POST"])
@permission_required("update", "record", "id")
def manage_tools(id):
    """Page to manage the calculation tools of the record with the given ID.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)

    tools = [tool.name for tool in get_calculation_tools()]
    tool = request.form.get("_tool")
    validated_args = {}

    if request.method == "POST" and tool in tools:
        parsed_args = parse_calculation_args(tool, request.form)

        if parsed_args.has_error:
            validated_args = parsed_args.results
            flash("Error parsing arguments.", "danger")
        else:
            task = Task.query.filter(
                Task.name == "kadi.plugins.run_calculation",
                Task.creator == current_user,
                Task.state.in_(["pending", "running"]),
            ).first()

            if task:
                flash("A calculation task is already running.", "info")
            else:
                task = start_run_calculation_task(
                    tool, record.id, parsed_args.data, current_user
                )

                if task:
                    flash("Calculation task started successfully.", "success")
                else:
                    flash("Error starting calculation task.", "danger")

            return redirect(url_for("records.manage_tools", id=record.id))

    return render_template(
        "records/manage_tools.html",
        title="Tools",
        record=record,
        js_resources={
            "record_base_url": url_for("records.records"),
            "get_tasks_endpoint": url_for("api.get_calculation_tasks", id=record.id),
            "get_tools_endpoint": url_for("api.get_calculation_tools", id=record.id),
            "tool": tool,
            "validated_args": validated_args,
        },
    )


@bp.route("/<int:id>/revisions")
@permission_required("read", "record", "id")
def view_revisions(id):
    """Page to view the revisions of the record with the given ID.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)
    return render_template(
        "records/view_revisions.html", title="Revisions", record=record
    )


@bp.route("/<int:record_id>/revisions/<int:revision_id>")
@permission_required("read", "record", "record_id")
def view_record_revision(record_id, revision_id):
    """Page to view a specific revision of the record with the given ID.

    :param record_id: The ID of the record.
    :param revision_id: The ID of the record revision.
    """
    record = Record.query.get_active_or_404(record_id)
    revision = Record._revision_class.query.get_or_404(revision_id)

    if record.id != revision.record_id:
        abort(404)

    return render_template(
        "records/view_revision.html",
        title="Revision",
        record=record,
        revision=revision,
    )


@bp.route("/<int:record_id>/files/revisions/<int:revision_id>")
@permission_required("read", "record", "record_id")
def view_file_revision(record_id, revision_id):
    """Page to view a specific file revision of the record with the given ID.

    :param record_id: The ID of the record.
    :param revision_id: The ID of the file revision.
    """
    record = Record.query.get_active_or_404(record_id)
    revision = File._revision_class.query.get_or_404(revision_id)

    if record.id != revision.file.record_id:
        abort(404)

    return render_template(
        "records/view_revision.html",
        title="Revision",
        record=record,
        revision=revision,
    )


@bp.route("/<int:id>/delete", methods=["POST"])
@permission_required("delete", "record", "id")
def delete_record(id):
    """Convenience endpoint to delete an existing record.

    For use in an HTML form. Does basically the same as the corresponding API endpoint.

    :param id: The ID of the record.
    """
    record = Record.query.get_active_or_404(id)

    _delete_record(record)
    db.session.commit()

    flash("Record deleted successfully.", "success")
    return redirect(url_for("records.records"))


@bp.route("/<int:record_id>/files/<uuid:file_id>")
@permission_required("read", "record", "record_id")
def view_file(record_id, file_id):
    """Page to view a specific file of the record with the given ID.

    :param record_id: The ID of the record.
    :param file_id: The ID of the file.
    """
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    return render_template(
        "records/view_file.html",
        record=record,
        file=file,
        js_resources={
            "get_file_preview_endpoint": url_for(
                "api.get_file_preview", record_id=record.id, file_id=file.id
            )
        },
    )


@bp.route("/<int:record_id>/files/<uuid:file_id>/edit", methods=["GET", "POST"])
@permission_required("update", "record", "record_id")
def edit_file(record_id, file_id):
    """Page to edit a specific file of the record with the given ID.

    :param record_id: The ID of the record.
    :param file_id: The ID of the file.
    """
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    form = EditFileForm(obj=file)
    if form.validate_on_submit():
        update_object(
            file,
            name=form.name.data,
            mimetype=form.mimetype.data,
            description=form.description.data,
        )

        create_revision(file)
        db.session.commit()

        flash("Changes saved successfully.", "success")
        return redirect(
            url_for("records.view_file", record_id=record.id, file_id=file.id)
        )

    return render_template(
        "records/edit_file.html", title="Edit", form=form, record=record, file=file
    )


@bp.route("/<int:record_id>/files/<uuid:file_id>/delete", methods=["POST"])
@permission_required("update", "record", "record_id")
def delete_file(record_id, file_id):
    """Convenience endpoint to delete an existing file.

    For use in an HTML form. Does basically the same as the corresponding API endpoint.

    :param record_id: The ID of the record.
    :param file_id: The ID of the file.
    """
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    _delete_file(file)
    db.session.commit()

    flash("File deleted successfully.", "success")
    return redirect(url_for("records.view_record", id=record.id))
