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

from flask import render_template
from flask import request
from flask_login import current_user
from flask_login import login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.core import json_response
from kadi.lib.tags.models import Tag
from kadi.lib.web import url_for
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.modules.templates.models import Template


api = partial(api.route, methods=["GET"])


@api("/tags/select", v=None)
@login_required
@internal_endpoint
def select_tags():
    """Search tags in dynamic selections.

    Similar to :func:`kadi.lib.resources.api.get_selected_resources` but specifically
    for tags of records and collections. Does not support the ``action`` and ``exclude``
    query parameters.
    """
    page = request.args.get("page", 1, type=int)
    term = request.args.get("term", "")

    queries = []
    for model in [Record, Collection]:
        tags_query = Tag.query.join(model.tags).filter(model.state == "active")

        queries.append(tags_query)

    tags = (
        queries[0]
        .union(*queries[1:])
        .filter(Tag.name.ilike(f"%{term}%"))
        .order_by(Tag.name)
        .paginate(page, 10, False)
    )

    data = {"results": [], "pagination": {"more": tags.has_next}}
    for tag in tags.items:
        data["results"].append({"id": tag.name, "text": tag.name})

    return json_response(200, data)


@api("/search", v=None)
@login_required
@internal_endpoint
def search_resources():
    """Quick search different resources.

    Supports the URL query parameter ``query`` to search different resources, currently
    of type :class:`.Record`, :class:`.Collection`, :class:`.Group` or
    :class:`.Template`. The attributes that will be searched depend on the model. Only
    the top five results are returned, ordered by their ``last_modified`` date.
    """
    search_query = request.args.get("query", "")

    records_query = get_permitted_objects(current_user, "read", "record")
    collections_query = get_permitted_objects(current_user, "read", "collection")
    groups_query = get_permitted_objects(current_user, "read", "group")
    templates_query = get_permitted_objects(current_user, "read", "template")

    resource_queries = []
    for model, query, identifier, filter_attrs, endpoint in [
        (
            Record,
            records_query,
            "title",
            ["title", "identifier"],
            "records.view_record",
        ),
        (
            Collection,
            collections_query,
            "title",
            ["title", "identifier"],
            "collections.view_collection",
        ),
        (Group, groups_query, "title", ["title", "identifier"], "groups.view_group"),
        (Template, templates_query, "name", ["name"], "templates.view_template"),
    ]:
        resources_query = query.with_entities(
            model.id,
            model.last_modified.label("last_modified"),
            getattr(model, identifier).label("identifier"),
            db.literal(model.__tablename__).label("type"),
            db.literal(endpoint).label("endpoint"),
        )

        resources_query = resources_query.filter(
            db.or_(
                *[
                    getattr(model, attr).ilike(f"%{search_query}%")
                    for attr in filter_attrs
                ]
            )
        )

        if hasattr(model, "state"):
            resources_query = resources_query.filter(model.state == "active")

        resource_queries.append(resources_query)

    resources = (
        resource_queries[0]
        .union(*resource_queries[1:])
        .order_by(db.desc("last_modified"))
        .limit(5)
    )

    data = []
    for resource in resources:
        data.append(
            {
                "endpoint": url_for(resource.endpoint, id=resource.id),
                "content": render_template(
                    "main/snippets/search.html",
                    identifier=resource.identifier,
                    type=resource.type.capitalize(),
                ),
            }
        )

    return json_response(200, data)
