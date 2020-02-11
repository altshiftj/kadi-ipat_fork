# pylint: disable=missing-function-docstring

from functools import partial

from flask import abort, request
from flask_login import current_user, login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.lib.flask import url_for
from kadi.modules.workflows.models import Workflow
from kadi.modules.workflows.schemas import WorkflowSchema


api = partial(api.route, methods=['GET'])


@api('/workflows/<int:id>')
@login_required
@scopes_required()
def get_workflow(id):
    workflow = Workflow.query.get_or_404(id)
    if workflow.creator != current_user:
        abort(404)

    schema = WorkflowSchema()
    workflow = schema.dump(workflow)

    return json_response(200, workflow)


@api('/workflows/select')
@login_required
@scopes_required()
def select_workflows():
    page = request.args.get('page', 1, type=int)
    term = request.args.get('term', '')

    workflows = current_user.workflows \
        .filter(Workflow.name.ilike('%{}%'.format(term))) \
        .order_by(Workflow.name) \
        .paginate(page, 10, False)

    results = {'results': []}
    for workflow in workflows.items:
        results['results'].append({
            'id': workflow.id,
            'text': workflow.name,
            'endpoint': url_for('api.get_workflow', id=workflow.id),
        })

    results['pagination'] = {
        'more': False,
    }

    return json_response(200, results)
