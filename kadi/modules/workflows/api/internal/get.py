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
from kadi.lib.api.utils import json_response
from kadi.lib.web import url_for
from kadi.modules.workflows.models import Workflow
from kadi.modules.workflows.schemas import WorkflowSchema


api = partial(api.route, methods=["GET"])


@api("/workflows/<int:id>", v=None)
@login_required
@internal_endpoint
def get_workflow(id):
    workflow = Workflow.query.get_or_404(id)
    if workflow.creator != current_user:
        abort(404)

    schema = WorkflowSchema()
    workflow = schema.dump(workflow)

    return json_response(200, workflow)


@api("/workflows/select", v=None)
@login_required
@internal_endpoint
def select_workflows():
    page = request.args.get("page", 1, type=int)
    term = request.args.get("term", "")

    workflows = (
        current_user.workflows.filter(Workflow.name.ilike("%{}%".format(term)))
        .order_by(Workflow.name)
        .paginate(page, 10, False)
    )

    data = {"results": [], "pagination": {"more": workflows.has_next}}
    for workflow in workflows.items:
        data["results"].append(
            {
                "id": workflow.id,
                "text": workflow.name,
                "endpoint": url_for("api.get_workflow", id=workflow.id),
            }
        )

    return json_response(200, data)
