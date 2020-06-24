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
from flask import abort
from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask_login import current_user
from flask_login import login_required

from .blueprint import bp
from .core import create_collection
from .core import delete_collection as _delete_collection
from .core import search_collections
from .core import update_collection
from .forms import AddPermissionsForm
from .forms import EditCollectionForm
from .forms import LinkResourcesForm
from .forms import NewCollectionForm
from .models import Collection
from .utils import get_export_data
from kadi.ext.db import db
from kadi.lib.forms import field_to_dict
from kadi.lib.resources.views import add_links
from kadi.lib.resources.views import add_roles
from kadi.lib.resources.views import copy_roles
from kadi.lib.tags.models import Tag
from kadi.lib.utils import create_pagination
from kadi.lib.web import paginated_request_data
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.core import permission_required
from kadi.modules.records.models import Record


@bp.route("")
@login_required
def collections():
    """Collection overview page.

    Allows users to search and filter for collections or create new ones.
    """
    page, per_page = paginated_request_data(page_max=100)

    query = request.args.get("query", "")
    sort = request.args.get("sort", "_score")
    tags = request.args.getlist("tag")
    tag_limit = request.args.get("tag_limit", 25, type=int)

    query_params = {
        "page": page,
        "per_page": per_page,
        "query": query,
        "sort": sort,
        "tag": tags,
        "tag_limit": tag_limit,
    }

    collections_query = get_permitted_objects(
        current_user, "read", "collection"
    ).active()

    search_results, total_collections = search_collections(
        query,
        sort=sort,
        tags=tags,
        page=page,
        per_page=per_page,
        collections_query=collections_query,
        highlight=True,
    )

    pagination = create_pagination(total_collections, page, per_page)

    tags = (
        collections_query.join(Collection.tags)
        .filter(Collection.state == "active")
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

    return render_template(
        "collections/collections.html",
        title="Collections",
        collections=search_results,
        total_collections=total_collections,
        tags=tags,
        total_tags=total_tags,
        pagination=pagination,
        query_params=query_params,
    )


@bp.route("/new", methods=["GET", "POST"])
@permission_required("create", "collection", None)
def new_collection():
    """Page to create a new collection."""
    copied_collection = None

    if request.method == "GET":
        # Copy a collections's metadata.
        copied_collection_id = request.args.get("collection", None, type=int)
        if copied_collection_id is not None:
            copied_collection = Collection.query.get(copied_collection_id)

    form = NewCollectionForm(collection=copied_collection)

    if request.method == "POST":
        if form.validate():
            collection = create_collection(
                identifier=form.identifier.data,
                title=form.title.data,
                description=form.description.data,
                visibility=form.visibility.data,
                tags=form.tags.data,
            )

            if collection:
                add_links(Record, collection.records, form.linked_records.data)
                copy_roles(collection, form.copy_permission.data)
                db.session.commit()

                flash("Collection created successfully.", "success")
                return redirect(
                    url_for("collections.view_collection", id=collection.id)
                )

        flash("Error creating collection.", "danger")

    return render_template(
        "collections/new_collection.html",
        title="New collection",
        form=form,
        js_resources={"title_field": field_to_dict(form.title)},
    )


@bp.route("/<int:id>/edit", methods=["GET", "POST"])
@permission_required("update", "collection", "id")
def edit_collection(id):
    """Page to edit an existing collection with the given ID.

    :param id: The ID of the collection.
    """
    collection = Collection.query.get_active_or_404(id)
    form = EditCollectionForm(collection)

    if request.method == "POST":
        if form.validate():
            if update_collection(
                collection,
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                visibility=form.visibility.data,
                tags=form.tags.data,
            ):
                db.session.commit()

                flash("Changes saved successfully.", "success")
                return redirect(
                    url_for("collections.view_collection", id=collection.id)
                )

        flash("Error editing collection.", "danger")

    return render_template(
        "collections/edit_collection.html",
        title="Edit",
        form=form,
        collection=collection,
        js_resources={"title_field": field_to_dict(form.title)},
    )


@bp.route("/<int:id>")
@permission_required("read", "collection", "id")
def view_collection(id):
    """Page to view the collection with the given ID.

    :param id: The ID of the collection.
    """
    collection = Collection.query.get_active_or_404(id)
    return render_template(
        "collections/view_collection.html",
        collection=collection,
        js_resources={
            "new_record_endpoint": url_for(
                "records.new_record", collection=collection.id
            )
        },
    )


@bp.route("/<int:id>/export/<export_type>")
@permission_required("read", "collection", "id")
def export_collection(id, export_type):
    """Page to view the exported data of a collection with the given ID.

    :param id: The ID of the collection.
    :param export_type: The export format. See
        :func:`kadi.modules.collections.core.get_export_data`.
    """
    collection = Collection.query.get_active_or_404(id)

    if export_type == "json":
        title = "JSON Export"
    else:
        abort(404)

    data = get_export_data(collection, export_type)

    return render_template(
        "collections/export_collection.html",
        title=title,
        collection=collection,
        export_type=export_type,
        data=data,
    )


@bp.route("/<int:id>/links", methods=["GET", "POST"])
@permission_required("link", "collection", "id")
def manage_links(id):
    """Page to link the collection with the given ID to other resources.

    :param id: The ID of the collection.
    """
    collection = Collection.query.get_active_or_404(id)

    form = LinkResourcesForm()
    if form.validate_on_submit():
        add_links(Record, collection.records, form.records.data)
        add_links(Group, collection.groups, form.groups.data)
        db.session.commit()
        flash("Changes saved successfully.", "success")

    return render_template(
        "collections/manage_links.html",
        title="Links",
        form=form,
        collection=collection,
    )


@bp.route("/<int:id>/permissions", methods=["GET", "POST"])
@permission_required("permissions", "collection", "id")
def manage_permissions(id):
    """Page to manage access permissions of the collection with the given ID.

    :param id: The ID of the collection.
    """
    collection = Collection.query.get_active_or_404(id)

    form = AddPermissionsForm()
    if form.validate_on_submit():
        add_roles(User, form.users.data, collection, form.role.data)
        add_roles(Group, form.groups.data, collection, form.role.data)
        flash("Changes saved successfully.", "success")
        db.session.commit()

    return render_template(
        "collections/manage_permissions.html",
        title="Permissions",
        form=form,
        collection=collection,
        js_resources={
            "get_collection_roles_endpoint": url_for("api.get_collection_roles"),
        },
    )


@bp.route("/<int:id>/revisions")
@permission_required("read", "collection", "id")
def view_revisions(id):
    """Page to view the revisions of the collection with the given ID.

    :param id: The ID of the collection.
    """
    collection = Collection.query.get_active_or_404(id)
    return render_template(
        "collections/view_revisions.html", title="Revisions", collection=collection
    )


@bp.route("/<int:collection_id>/revisions/<int:revision_id>")
@permission_required("read", "collection", "collection_id")
def view_revision(collection_id, revision_id):
    """Page to view a specific revision of the collection with the given ID.

    :param collection_id: The ID of the collection.
    :param revision_id: The ID of the collection revision.
    """
    collection = Collection.query.get_active_or_404(collection_id)
    revision = Collection._revision_class.query.get_or_404(revision_id)

    if collection.id != revision.collection_id:
        abort(404)

    return render_template(
        "collections/view_revision.html",
        title="Revision",
        collection=collection,
        revision=revision,
    )


@bp.route("/<int:id>/delete", methods=["POST"])
@permission_required("delete", "collection", "id")
def delete_collection(id):
    """Convenience endpoint to delete an existing collection.

    For use in an HTML form. Does basically the same as the corresponding API endpoint.

    :param id: The ID of the collection.
    """
    collection = Collection.query.get_active_or_404(id)

    _delete_collection(collection)
    db.session.commit()

    flash("Collection deleted successfully.", "success")
    return redirect(url_for("collections.collections"))
