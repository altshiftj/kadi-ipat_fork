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
from kadi.lib.storage.local import preview_thumbnail
from kadi.lib.web import paginated_request_data
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.core import search_groups
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.permissions.utils import get_object_roles
from kadi.modules.permissions.utils import get_user_roles
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=["GET"])


@api("/groups")
@login_required
@scopes_required("group.read")
def get_groups():
    """Search and filter for groups.

    This endpoint supports pagination.

    :query query: (optional) A search query.
    :query sort: (optional) Order of the results, one of ``"_score"``,
        ``"last_modified"``, ``"-last_modified"``, ``"created_at"``, ``"-created_at"``,
        ``"title"``, ``"-title"``, ``"identifier"`` or ``"-identifier"``. Defaults to
        ``"_score"`` if a query is given and to ``"-last_modified"`` otherwise.
    :status 200: Return the search results.
    """
    page, per_page = paginated_request_data(page_max=100)

    query = request.args.get("query", "")
    sort = request.args.get("sort", "_score")

    groups, total_groups = search_groups(query, sort=sort, page=page, per_page=per_page)

    data = create_pagination_data(
        total_groups, page, per_page, "api.get_groups", query=query, sort=sort
    )

    schema = GroupSchema(many=True)
    groups = schema.dump(groups)

    data["items"] = groups
    data["_links"] = {"roles": url_for("api.get_group_roles")}
    data["_actions"] = {"new_group": url_for("api.new_group")}

    return json_response(200, data)


@api("/groups/<int:id>")
@permission_required("read", "group", "id")
@scopes_required("group.read")
def get_group(id):
    """Get the group with the given ID.

    :status 200: Return the group.
    """
    group = Group.query.get_active_or_404(id)

    schema = GroupSchema()
    group = schema.dump(group)

    return json_response(200, group)


@api("/groups/identifier/<identifier:identifier>")
@login_required
@scopes_required("group.read")
def get_group_by_identifier(identifier):
    group = Group.query.filter_by(identifier=identifier, state="active").first_or_404()

    if not has_permission(current_user, "read", "group", object_id=group.id):
        abort(403)

    schema = GroupSchema()
    group = schema.dump(group)

    return json_response(200, group)


@api("/groups/roles")
@login_required
def get_group_roles():
    roles = get_object_roles("group")
    return json_response(200, roles)


@api("/groups/<int:id>/records")
@permission_required("read", "group", "id")
@scopes_required("group.read", "record.read")
def get_group_records(id):
    group = Group.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    linkable = request.args.get("linkable", False, type=bool)

    paginated_records = get_linked_resources(
        Record, group.records, linkable_only=linkable
    ).paginate(page, per_page, False)

    data = create_pagination_data(
        paginated_records.total, page, per_page, "api.get_group_records", id=group.id
    )

    schemas = RecordSchema(many=True, linked_group=group)
    records = schemas.dump(paginated_records.items)
    data["items"] = records

    return json_response(200, data)


@api("/groups/<int:id>/collections")
@permission_required("read", "group", "id")
@scopes_required("group.read", "collection.read")
def get_group_collections(id):
    group = Group.query.get_active_or_404(id)

    page, per_page = paginated_request_data()
    linkable = request.args.get("linkable", False, type=bool)

    paginated_collections = get_linked_resources(
        Collection, group.collections, linkable_only=linkable
    ).paginate(page, per_page, False)

    data = create_pagination_data(
        paginated_collections.total,
        page,
        per_page,
        "api.get_group_collections",
        id=group.id,
    )

    schema = CollectionSchema(many=True, linked_group=group)
    collections = schema.dump(paginated_collections.items)
    data["items"] = collections

    return json_response(200, data)


@api("/groups/<int:id>/members")
@permission_required("read", "group", "id")
@scopes_required("group.read", "user.read")
def get_group_members(id):
    group = Group.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    paginated_user_roles = (
        get_user_roles("group", object_id=id)
        .filter(User.id != group.creator.id)
        .order_by(User.id)
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_user_roles.total,
        page,
        per_page,
        "api.get_group_members",
        id=group.id,
    )

    schema = UserRoleSchema(group=group)
    members = schema.dump_from_iterable(paginated_user_roles.items)
    data["items"] = members

    return json_response(200, data)


@api("/groups/<int:id>/image")
@permission_required("read", "group", "id")
@scopes_required("group.read")
def preview_group_image(id):
    group = Group.query.get_active_or_404(id)

    if group.image_name:
        return preview_thumbnail(str(group.image_name))

    abort(404)


@api("/groups/<int:id>/revisions")
@permission_required("read", "group", "id")
@scopes_required("group.read")
def get_group_revisions(id):
    group = Group.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    revisions = (
        group.revisions.join(Revision)
        .order_by(Revision.timestamp.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        revisions.total, page, per_page, "api.get_group_revisions", id=group.id
    )

    schema = ObjectRevisionSchema(
        many=True,
        schema=GroupSchema,
        api_endpoint="api.get_group_revision",
        view_endpoint="groups.view_revision",
        endpoint_args={"group_id": group.id},
    )
    revisions = schema.dump(revisions.items)
    data["items"] = revisions

    return json_response(200, data)


@api("/groups/<int:group_id>/revisions/<int:revision_id>")
@permission_required("read", "group", "group_id")
@scopes_required("group.read")
def get_group_revision(group_id, revision_id):
    group = Group.query.get_active_or_404(group_id)
    revision = Group._revision_class.query.get_or_404(revision_id)

    if group.id != revision.group_id:
        abort(404)

    schema = ObjectRevisionSchema(
        schema=GroupSchema,
        api_endpoint="api.get_group_revision",
        view_endpoint="groups.view_revision",
        endpoint_args={"group_id": group.id},
    )
    revision = schema.dump(revision)

    return json_response(200, revision)
