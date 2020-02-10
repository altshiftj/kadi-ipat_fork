from flask import render_template
from flask_login import login_required

from kadi.lib.flask import url_for

from .blueprint import bp


@bp.route('')
@login_required
def workflows():
    """Workflow overview page."""
    return render_template('workflows/workflows.html', title='Workflows')


@bp.route('/editor')
@login_required
def editor():
    """Page for the workflow editor application."""
    return render_template(
        'workflows/editor.html',
        title='Workflow Editor',
        js_resources={
            'new_workflow_endpoint': url_for('api.new_workflow'),
        }
    )
