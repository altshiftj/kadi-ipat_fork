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
from flask_login import current_user
from flask_login import login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.core import json_response
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import create_pagination_data
from kadi.lib.resources.utils import get_linked_resources
from kadi.lib.revisions.models import Revision
from kadi.lib.revisions.schemas import ObjectRevisionSchema
from kadi.lib.web import download_string
from kadi.lib.web import paginated_request_data
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.collections.core import search_collections
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.collections.utils import get_export_data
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
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=["GET"])


@api("/collections")
@login_required
@scopes_required("collection.read")
def get_collections():
    """Search and filter for collections.

    This endpoint supports pagination.

    :query query: (optional) A search query.
    :query sort: (optional) Order of the results, one of ``"_score"``,
        ``"last_modified"``, ``"-last_modified"``, ``"created_at"``, ``"-created_at"``,
        ``"title"``, ``"-title"``, ``"identifier"`` or ``"-identifier"``. Defaults to
        ``"_score"`` if a query is given and to ``"-last_modified"`` otherwise.
    :query tag: (optional) Tags to filter for. Can be specified more than once in which
        case all given tags are filtered using an *OR* operation.
    :status 200: Return the search results.
    """
    page, per_page = paginated_request_data(page_max=100)

    query = request.args.get("query", "")
    sort = request.args.get("sort", "_score")
    tags = request.args.getlist("tag")

    collections, total_collections = search_collections(
        query, sort=sort, tags=tags, page=page, per_page=per_page
    )

    data = create_pagination_data(
        total_collections,
        page,
        per_page,
        "api.get_collections",
        query=query,
        sort=sort,
        tag=tags,
    )

    schema = CollectionSchema(many=True)
    collections = schema.dump(collections)

    data["items"] = collections
    data["_links"] = {"roles": url_for("api.get_collection_roles")}
    data["_actions"] = {"new_collection": url_for("api.new_collection")}

    return json_response(200, data)


@api("/collections/<int:id>")
@permission_required("read", "collection", "id")
@scopes_required("collection.read")
def get_collection(id):
    """Get the collection with the given ID.

    :status 200: Return the collection.
    """
    collection = Collection.query.get_active_or_404(id)

    schema = CollectionSchema()
    collection = schema.dump(collection)

    return json_response(200, collection)


@api("/collections/identifier/<identifier:identifier>")
@login_required
@scopes_required("collection.read")
def get_collection_by_identifier(identifier):
    collection = Collection.query.filter_by(
        identifier=identifier, state="active"
    ).first_or_404()

    if not has_permission(current_user, "read", "collection", object_id=collection.id):
        abort(403)

    schema = CollectionSchema()
    collection = schema.dump(collection)

    return json_response(200, collection)


@api("/collections/roles")
@login_required
def get_collection_roles():
    roles = get_object_roles("collection")
    return json_response(200, roles)


@api("/collections/<int:id>/export/<export_type>")
@permission_required("read", "collection", "id")
@scopes_required("collection.read")
def download_collection_export(id, export_type):
    collection = Collection.query.get_active_or_404(id)
    data = get_export_data(collection, export_type)

    if export_type == "json":
        filename = collection.identifier + ".json"
        mimetype = "application/json"
    else:
        abort(404)

    return download_string(data, filename, mimetype)


@api("/collections/<int:id>/records")
@permission_required("read", "collection", "id")
@scopes_required("collection.read", "record.read")
def get_collection_records(id):
    collection = Collection.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    linkable = request.args.get("linkable", False, type=bool)

    paginated_records = get_linked_resources(
        Record, collection.records, linkable_only=linkable
    ).paginate(page, per_page, False)

    data = create_pagination_data(
        paginated_records.total,
        page,
        per_page,
        "api.get_collection_records",
        id=collection.id,
    )

    schema = RecordSchema(many=True, linked_collection=collection)
    records = schema.dump(paginated_records.items)
    data["items"] = records

    return json_response(200, data)


@api("/collections/<int:id>/groups")
@permission_required("read", "collection", "id")
@scopes_required("collection.read", "group.read")
def get_collection_groups(id):
    collection = Collection.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    linkable = request.args.get("linkable", False, type=bool)

    paginated_groups = get_linked_resources(
        Group, collection.groups, linkable_only=linkable
    ).paginate(page, per_page, False)

    data = create_pagination_data(
        paginated_groups.total,
        page,
        per_page,
        "api.get_collection_groups",
        id=collection.id,
    )

    schema = GroupSchema(many=True, linked_collection=collection)
    groups = schema.dump(paginated_groups.items)
    data["items"] = groups

    return json_response(200, data)


@api("/collections/<int:id>/roles/users")
@permission_required("read", "collection", "id")
@scopes_required("collection.read", "user.read")
def get_collection_user_roles(id):
    collection = Collection.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    paginated_user_roles = (
        get_user_roles("collection", object_id=id)
        .filter(User.id != collection.creator.id)
        .order_by(User.id)
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_user_roles.total,
        page,
        per_page,
        "api.get_collection_user_roles",
        id=collection.id,
    )

    schema = UserRoleSchema(obj=collection)
    user_roles = schema.dump_from_iterable(paginated_user_roles.items)
    data["items"] = user_roles

    return json_response(200, data)


@api("/collections/<int:id>/roles/groups")
@permission_required("read", "collection", "id")
@scopes_required("collection.read", "group.read")
def get_collection_group_roles(id):
    collection = Collection.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    group_ids = get_permitted_objects(current_user, "read", "group").with_entities(
        Group.id
    )

    # Already filtered for active groups.
    paginated_group_roles = (
        get_group_roles("collection", object_id=id)
        .filter(Group.id.in_(group_ids))
        .order_by(Group.id)
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_group_roles.total,
        page,
        per_page,
        "api.get_collection_group_roles",
        id=collection.id,
    )

    schema = GroupRoleSchema(obj=collection)
    group_roles = schema.dump_from_iterable(paginated_group_roles.items)
    data["items"] = group_roles

    return json_response(200, data)


@api("/collections/<int:id>/revisions")
@permission_required("read", "collection", "id")
@scopes_required("collection.read")
def get_collection_revisions(id):
    collection = Collection.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    revisions = (
        collection.revisions.join(Revision)
        .order_by(Revision.timestamp.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        revisions.total,
        page,
        per_page,
        "api.get_collection_revisions",
        id=collection.id,
    )

    schema = ObjectRevisionSchema(
        many=True,
        schema=CollectionSchema,
        api_endpoint="api.get_collection_revision",
        view_endpoint="collections.view_revision",
        endpoint_args={"collection_id": collection.id},
    )
    revisions = schema.dump(revisions.items)
    data["items"] = revisions

    return json_response(200, data)


@api("/collections/<int:collection_id>/revisions/<int:revision_id>")
@permission_required("read", "collection", "collection_id")
@scopes_required("collection.read")
def get_collection_revision(collection_id, revision_id):
    collection = Collection.query.get_active_or_404(collection_id)
    revision = Collection._revision_class.query.get_or_404(revision_id)

    if collection.id != revision.collection_id:
        abort(404)

    schema = ObjectRevisionSchema(
        schema=CollectionSchema,
        api_endpoint="api.get_collection_revision",
        view_endpoint="collections.view_revision",
        endpoint_args={"collection_id": collection.id},
    )
    revision = schema.dump(revision)

    return json_response(200, revision)
