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
from kadi.lib.resources.api import change_role
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.templates.core import update_template
from kadi.modules.templates.models import Template
from kadi.modules.templates.schemas import TemplateSchema


api = partial(api.route, methods=["PATCH"])


@api("/templates/<int:id>")
@permission_required("update", "template", "id")
@scopes_required("template.update")
def edit_template(id):
    template = Template.query.get_or_404(id)

    schema = TemplateSchema(type=template.type, exclude=["id", "type"], partial=True)
    data = schema.load_or_400(request.get_json())

    update_template(template, **data)
    db.session.commit()

    schema = TemplateSchema()
    template = schema.dump(template)

    return json_response(200, template)


@api("/templates/<int:template_id>/roles/users/<int:user_id>")
@permission_required("permissions", "template", "template_id")
@scopes_required("template.permissions")
def change_template_user_role(template_id, user_id):
    template = Template.query.get_or_404(template_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=["role.name"])
    data = schema.load_or_400(request.get_json())

    return change_role(user, template, data["role"]["name"])


@api("/templates/<int:template_id>/roles/groups/<int:group_id>")
@permission_required("permissions", "template", "template_id")
@scopes_required("template.permissions")
def change_template_group_role(template_id, group_id):
    template = Template.query.get_or_404(template_id)
    group = Group.query.get_active_or_404(group_id)

    schema = GroupRoleSchema(only=["role.name"])
    data = schema.load_or_400(request.get_json())

    return change_role(group, template, data["role"]["name"])
