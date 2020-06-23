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
from flask_login import current_user
from flask_login import login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.core import json_response
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import create_pagination_data
from kadi.lib.web import paginated_request_data
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.permissions.utils import get_group_roles
from kadi.modules.permissions.utils import get_object_roles
from kadi.modules.permissions.utils import get_user_roles
from kadi.modules.templates.models import Template
from kadi.modules.templates.schemas import TemplateSchema


api = partial(api.route, methods=["GET"])


@api("/templates")
@login_required
@scopes_required("template.read")
def get_templates():
    page, per_page = paginated_request_data()
    filter = request.args.get("filter", "").strip()

    paginated_templates = (
        get_permitted_objects(current_user, "read", "template")
        .filter(Template.name.ilike(f"%{filter}%"))
        .order_by(Template.last_modified.desc())
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_templates.total, page, per_page, "api.get_templates", filter=filter
    )

    schema = TemplateSchema(many=True)
    templates = schema.dump(paginated_templates.items)

    data["items"] = templates
    data["_actions"] = {"new_template": url_for("api.new_template")}

    return json_response(200, data)


@api("/templates/<int:id>")
@permission_required("read", "template", "id")
@scopes_required("template.read")
def get_template(id):
    template = Template.query.get_or_404(id)

    schema = TemplateSchema()
    template = schema.dump(template)

    return json_response(200, template)


@api("/templates/roles")
@login_required
def get_template_roles():
    roles = get_object_roles("template")
    return json_response(200, roles)


@api("/templates/<int:id>/roles/users")
@permission_required("read", "template", "id")
@scopes_required("template.read", "user.read")
def get_template_user_roles(id):
    template = Template.query.get_or_404(id)

    page, per_page = paginated_request_data()

    paginated_user_roles = (
        get_user_roles("template", object_id=id)
        .filter(User.id != template.creator.id)
        .order_by(User.id)
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_user_roles.total,
        page,
        per_page,
        "api.get_template_user_roles",
        id=template.id,
    )

    schema = UserRoleSchema(obj=template)
    user_roles = schema.dump_from_iterable(paginated_user_roles.items)
    data["items"] = user_roles

    return json_response(200, data)


@api("/templates/<int:id>/roles/groups")
@permission_required("read", "template", "id")
@scopes_required("template.read", "group.read")
def get_template_group_roles(id):
    template = Template.query.get_or_404(id)

    page, per_page = paginated_request_data()

    group_ids = get_permitted_objects(current_user, "read", "group").with_entities(
        Group.id
    )

    # Already filtered for active groups.
    paginated_group_roles = (
        get_group_roles("template", object_id=id)
        .filter(Group.id.in_(group_ids))
        .order_by(Group.id)
        .paginate(page, per_page, False)
    )

    data = create_pagination_data(
        paginated_group_roles.total,
        page,
        per_page,
        "api.get_template_group_roles",
        id=template.id,
    )

    schema = GroupRoleSchema(obj=template)
    group_roles = schema.dump_from_iterable(paginated_group_roles.items)
    data["items"] = group_roles

    return json_response(200, data)
