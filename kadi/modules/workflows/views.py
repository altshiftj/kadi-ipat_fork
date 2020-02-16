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
