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
from functools import partial

from flask import abort
from flask import current_app
from flask import request
from flask_login import current_user
from flask_login import login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import json_response
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import create_pagination_data
from kadi.lib.storage.local import preview_thumbnail
from kadi.lib.web import paginated_request_data
from kadi.modules.accounts.models import Identity
from kadi.modules.accounts.models import User
from kadi.modules.accounts.schemas import IdentitySchema
from kadi.modules.accounts.schemas import UserSchema
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.groups.utils import get_user_groups as _get_user_groups
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema
from kadi.modules.templates.models import Template
from kadi.modules.templates.schemas import TemplateSchema


api = partial(api.route, methods=["GET"])


@api("/users")
@login_required
@scopes_required("user.read")
def get_users():
    """Get all users.

    This endpoint supports pagination.

    :query filter: (optional) Filter users by username and displayname of their
        identity.
    :status 200: Return the users, ordered by creation date.
    """
    page, per_page = paginated_request_data()
    filter = request.args.get("filter", "").strip()

    identity_queries = []
    for provider_config in current_app.config["AUTH_PROVIDERS"].values():
        model = provider_config["identity_class"]
        identities_query = model.query.filter(
            db.or_(
                model.displayname.ilike(f"%{filter}%"),
                model.username.ilike(f"%{filter}%"),
            ),
        ).with_entities(model.user_id.label("id"))

        identity_queries.append(identities_query)

    user_ids_query = identity_queries[0].union(*identity_queries[1:])

    # No need to filter out merged users, as they do not have any identities and
    # therefore should not appear here anyway.
    users = (
        User.query.filter(User.id.in_(user_ids_query))
        .order_by(User.created_at.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        users.total, page, per_page, "api.get_users", filter=filter
    )

    schema = UserSchema(many=True)
    users = schema.dump(users.items)
    data["items"] = users

    return json_response(200, data)


@api("/users/<int:id>")
@login_required
@scopes_required("user.read")
def get_user(id):
    """Get the user with the given ID.

    :status 200: Return the user.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    schema = UserSchema()
    user = schema.dump(user)

    return json_response(200, user)


@api("/users/<int:id>/identities")
@login_required
@scopes_required("user.read")
def get_user_identities(id):
    """Get all identities of the user with the given ID.

    :status 200: Return the identities, ordered by type.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    identities = user.identities.order_by(Identity.type)

    schema = IdentitySchema(many=True)
    identities = schema.dump(identities)

    return json_response(200, identities)


@api("/users/<int:id>/records")
@login_required
@scopes_required("user.read", "record.read")
def get_user_records(id):
    """Get all created or shared records of the user with the given ID.

    :status 200: Return the records, ordered by last modification date.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    page, per_page = paginated_request_data()
    filter = request.args.get("filter", "").strip()
    shared = request.args.get("shared")

    resource_creator = user
    resource_viewer = current_user

    if shared:
        resource_creator = current_user
        resource_viewer = user

    record_ids = (
        get_permitted_objects(resource_viewer, "read", "record")
        .active()
        .with_entities(Record.id)
    )

    paginated_records = (
        resource_creator.records.filter(
            Record.id.in_(record_ids),
            db.or_(
                Record.title.ilike(f"%{filter}%"),
                Record.identifier.ilike(f"%{filter}%"),
            ),
        )
        .order_by(Record.last_modified.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_records.total,
        page,
        per_page,
        "api.get_user_records",
        id=resource_creator.id,
        filter=filter,
        shared=shared,
    )

    schema = RecordSchema(many=True)
    records = schema.dump(paginated_records.items)
    data["items"] = records

    return json_response(200, data)


@api("/users/<int:id>/collections")
@login_required
@scopes_required("user.read", "collection.read")
def get_user_collections(id):
    """Get all created or shared collections of the user with the given ID.

    :status 200: Return the collections, ordered by last modification date.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    page, per_page = paginated_request_data()
    filter = request.args.get("filter", "").strip()
    shared = request.args.get("shared")

    resource_creator = user
    resource_viewer = current_user

    if shared:
        resource_creator = current_user
        resource_viewer = user

    collection_ids = (
        get_permitted_objects(resource_viewer, "read", "collection")
        .active()
        .with_entities(Collection.id)
    )

    paginated_collections = (
        resource_creator.collections.filter(
            Collection.id.in_(collection_ids),
            db.or_(
                Collection.title.ilike(f"%{filter}%"),
                Collection.identifier.ilike(f"%{filter}%"),
            ),
        )
        .order_by(Collection.last_modified.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_collections.total,
        page,
        per_page,
        "api.get_user_collections",
        id=resource_creator.id,
        filter=filter,
        shared=shared,
    )

    schema = CollectionSchema(many=True)
    collections = schema.dump(paginated_collections.items)
    data["items"] = collections

    return json_response(200, data)


@api("/users/<int:id>/templates")
@login_required
@scopes_required("user.read", "template.read")
def get_user_templates(id):
    """Get all created or shared templates of the user with the given ID.

    :status 200: Return the templates, ordered by last modification date.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    page, per_page = paginated_request_data()
    filter = request.args.get("filter", "").strip()
    shared = request.args.get("shared")

    resource_creator = user
    resource_viewer = current_user

    if shared:
        resource_creator = current_user
        resource_viewer = user

    template_ids = get_permitted_objects(
        resource_viewer, "read", "template"
    ).with_entities(Template.id)

    paginated_templates = (
        resource_creator.templates.filter(
            Template.id.in_(template_ids), Template.name.ilike(f"%{filter}%"),
        )
        .order_by(Template.last_modified.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_templates.total,
        page,
        per_page,
        "api.get_user_templates",
        id=resource_creator.id,
        filter=filter,
        shared=shared,
    )

    schema = TemplateSchema(many=True)
    templates = schema.dump(paginated_templates.items)
    data["items"] = templates

    return json_response(200, data)


@api("/users/<int:id>/groups")
@login_required
@scopes_required("user.read", "group.read")
def get_user_groups(id):
    """Get all groups the user with the given ID is a member of.

    :status 200: Return the groups, ordered by last modification date.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    page, per_page = paginated_request_data()
    filter = request.args.get("filter", "").strip()

    group_ids = get_permitted_objects(current_user, "read", "group").with_entities(
        Group.id
    )

    # Already filtered for active groups.
    paginated_groups = (
        _get_user_groups(user)
        .filter(
            Group.id.in_(group_ids),
            db.or_(
                Group.title.ilike(f"%{filter}%"), Group.identifier.ilike(f"%{filter}%")
            ),
        )
        .order_by(Group.last_modified.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_groups.total,
        page,
        per_page,
        "api.get_user_groups",
        id=user.id,
        filter=filter,
    )

    schema = GroupSchema(many=True)
    groups = schema.dump(paginated_groups.items)
    data["items"] = groups

    return json_response(200, data)


@api("/users/<int:id>/image")
@login_required
@scopes_required("user.read")
def preview_user_image(id):
    """Get the profile image of the user with the given ID.

    :status 200: Return the image.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    if user.image_name:
        return preview_thumbnail(str(user.image_name))

    abort(404)
