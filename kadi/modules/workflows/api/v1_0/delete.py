# pylint: disable=missing-function-docstring

from functools import partial

from flask import abort
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.modules.workflows.models import Workflow


api = partial(api.route, methods=['DELETE'])


@api('/workflows/<int:id>')
@login_required
@scopes_required()
def remove_workflow(id):
    workflow = Workflow.query.get_or_404(id)
    if workflow.creator != current_user:
        abort(404)

    db.session.delete(workflow)
    db.session.commit()

    return json_response(204)
