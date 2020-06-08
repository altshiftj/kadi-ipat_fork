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
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.core import json_response
from kadi.lib.api.utils import create_pagination_data
from kadi.lib.web import paginated_request_data
from kadi.lib.web import url_for
from kadi.modules.templates.models import MetadataTemplate
from kadi.modules.templates.schemas import MetadataTemplateSchema


api = partial(api.route, methods=["GET"])


@api("/templates/metadata", v=None)
@login_required
@internal_endpoint
def get_metadata_templates():
    page, per_page = paginated_request_data()

    templates = current_user.metadata_templates.order_by(
        MetadataTemplate.last_modified.desc()
    ).paginate(page, per_page, False)

    data = create_pagination_data(
        templates.total, page, per_page, "api.get_metadata_templates"
    )

    schema = MetadataTemplateSchema(many=True)
    templates = schema.dump(templates.items)

    data["items"] = templates
    data["_actions"] = {"new_template": url_for("api.new_metadata_template")}

    return json_response(200, data)


@api("/templates/metadata/<int:id>", v=None)
@login_required
@internal_endpoint
def get_metadata_template(id):
    template = MetadataTemplate.query.get_or_404(id)
    if template.creator != current_user:
        abort(404)

    schema = MetadataTemplateSchema()
    template = schema.dump(template)

    return json_response(200, template)


@api("/templates/metadata/select", v=None)
@login_required
@internal_endpoint
def select_metadata_templates():
    page = request.args.get("page", 1, type=int)
    term = request.args.get("term", "")

    templates = (
        current_user.metadata_templates.filter(MetadataTemplate.name.ilike(f"%{term}%"))
        .order_by(MetadataTemplate.name)
        .paginate(page, 10, False)
    )

    data = {"results": [], "pagination": {"more": templates.has_next}}
    for template in templates.items:
        data["results"].append(
            {
                "id": template.id,
                "text": template.name,
                "endpoint": url_for("api.get_metadata_template", id=template.id),
            }
        )

    return json_response(200, data)
