# pylint: disable=missing-function-docstring

from functools import partial

from flask import request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.modules.workflows.models import Workflow
from kadi.modules.workflows.schemas import WorkflowSchema


api = partial(api.route, methods=['POST'])


@api('/workflows')
@login_required
@scopes_required()
def new_workflow():
    schema = WorkflowSchema()
    data = schema.load_or_400(request.get_json())

    workflow = Workflow.create(creator=current_user, **data)
    db.session.commit()

    workflow = WorkflowSchema().dump(workflow)
    return json_response(201, workflow)
