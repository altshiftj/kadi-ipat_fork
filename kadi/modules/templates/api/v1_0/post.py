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

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import json_response
from kadi.lib.api.core import scopes_required
from kadi.lib.resources.api import add_role
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.templates.core import create_template
from kadi.modules.templates.models import Template
from kadi.modules.templates.schemas import TemplateSchema


api = partial(api.route, methods=["POST"])


@api("/templates")
@permission_required("create", "template", None)
@scopes_required("template.create")
def new_template():
    schema = TemplateSchema()
    data = schema.load_or_400(request.get_json())

    template = create_template(**data)
    db.session.commit()

    template = schema.dump(template)
    return json_response(201, template)


@api("/templates/<int:id>/roles/users")
@permission_required("permissions", "template", "id")
@scopes_required("template.permissions")
def add_template_user_role(id):
    template = Template.query.get_or_404(id)

    schema = UserRoleSchema(only=["user.id", "role.name"])
    data = schema.load_or_400(request.get_json())

    user = User.query.get_or_404(data["user"]["id"])
    return add_role(user, template, data["role"]["name"])


@api("/templates/<int:id>/roles/groups")
@permission_required("permissions", "template", "id")
@scopes_required("template.permissions")
def add_template_group_role(id):
    template = Template.query.get_or_404(id)

    schema = GroupRoleSchema(only=["group.id", "role.name"])
    data = schema.load_or_400(request.get_json())

    group = Group.query.get_active_or_404(data["group"]["id"])
    return add_role(group, template, data["role"]["name"])
