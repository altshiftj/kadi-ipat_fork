# pylint: disable=missing-function-docstring

from functools import partial

from flask import abort, request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.lib.db import update_object
from kadi.modules.workflows.models import Workflow
from kadi.modules.workflows.schemas import WorkflowSchema


api = partial(api.route, methods=['PATCH'])


@api('/workflows/<int:id>')
@login_required
@scopes_required()
def edit_workflow(id):
    workflow = Workflow.query.get_or_404(id)
    if workflow.creator != current_user:
        abort(404)

    schema = WorkflowSchema(partial=True)
    data = schema.load_or_400(request.get_json())

    update_object(workflow, **data)
    db.session.commit()

    schema = WorkflowSchema()
    workflow = schema.dump(workflow)

    return json_response(200, workflow)
