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

from flask_babel import gettext as _
from flask_login import current_user
from flask_login import login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import bp
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.core import json_response
from kadi.lib.tags.models import Tag
from kadi.lib.web import qparam
from kadi.lib.web import url_for
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.modules.templates.models import Template


route = partial(bp.route, methods=["GET"])


@route("/tags/select", v=None)
@login_required
@internal_endpoint
@qparam("page", 1, type=int)
@qparam("term", "")
def select_tags(qparams):
    """Search tags in dynamic selections.

    Similar to :func:`kadi.lib.resources.api.get_selected_resources`. Only the tags of
    resources the current user has read permission for are returned.
    """
    queries = []
    for model in [Record, Collection]:
        filter_query = get_permitted_objects(
            current_user, "read", model.__tablename__
        ).with_entities(model.id)

        tags_query = Tag.query.join(model.tags).filter(
            model.state == "active", model.id.in_(filter_query)
        )
        queries.append(tags_query)

    # The union already selects distinct values.
    tags = (
        queries[0]
        .union(*queries[1:])
        .filter(Tag.name.ilike(f"%{qparams['term']}%"))
        .order_by(Tag.name)
        .with_entities(Tag.name)
        .paginate(qparams["page"], 10, False)
    )

    data = {"results": [], "pagination": {"more": tags.has_next}}
    for tag in tags.items:
        data["results"].append({"id": tag[0], "text": tag[0]})

    return json_response(200, data)


@route("/search", v=None)
@login_required
@internal_endpoint
@qparam("query", "")
def search_resources(qparams):
    """Search for different resources.

    Currently used in the base navigation quick search. Supports resources of type
    :class:`.Record`, :class:`.Collection`, :class:`.Group` and :class:`.Template`. The
    attributes that will be searched depend on the model.
    """
    resource_types = {
        "record": _("Record"),
        "collection": _("Collection"),
        "group": _("Group"),
        "template": _("Template"),
    }

    records_query = get_permitted_objects(current_user, "read", "record")
    collections_query = get_permitted_objects(current_user, "read", "collection")
    groups_query = get_permitted_objects(current_user, "read", "group")
    templates_query = get_permitted_objects(current_user, "read", "template")

    resource_queries = []
    resource_args = ["identifier", "@", ["title", "identifier"]]

    for model, query, identifier, affix, filter_attrs, endpoint in [
        (Record, records_query, *resource_args, "records.view_record"),
        (Collection, collections_query, *resource_args, "collections.view_collection"),
        (Group, groups_query, *resource_args, "groups.view_group"),
        (Template, templates_query, "name", "", ["name"], "templates.view_template"),
    ]:
        resources_query = query.with_entities(
            model.id,
            model.last_modified.label("last_modified"),
            getattr(model, identifier).label("identifier"),
            db.literal(model.__tablename__).label("type"),
            db.literal(endpoint).label("endpoint"),
            db.literal(affix).label("affix"),
        )

        resources_query = resources_query.filter(
            db.or_(
                *[
                    getattr(model, attr).ilike(f"%{qparams['query']}%")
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
                "identifier": resource.affix + resource.identifier,
                "type": resource_types[resource.type],
                "timestamp": resource.last_modified,
                "endpoint": url_for(resource.endpoint, id=resource.id),
            }
        )

    return json_response(200, data)
