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


# pylint: skip-file


from flask import current_app

from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.ext.plugin_engine import plugin_engine
from kadi.lib.revisions.utils import revision_context
from kadi.lib.tasks.core import launch_task
from kadi.lib.tasks.models import Task
from kadi.modules.accounts.models import User
from kadi.modules.records.models import Record


def _mark_as_failed(task):
    db.session.rollback()
    task.state = 'failure'
    db.session.commit()
    return False


@celery.task(name='kadi.plugins.run_calculation', bind=True)
def _run_calculation_task(self, plugin, record_id, args, **kwargs):
    task = Task.query.get(self.request.id)

    if task.is_revoked:
        return False

    user = User.query.get(kwargs['_meta']['user'])
    plugin = plugin_engine.get_plugin(plugin)
    record = Record.query.get(record_id)

    try:
        with revision_context(user):
            result = plugin.calculate(record, args, user, task)

        if result is None:
            return _mark_as_failed(task)

        task.result = result
        db.session.commit()
        return True

    except Exception as e:
        current_app.logger.exception(e)
        return _mark_as_failed(task)


def start_run_calculation_task(plugin, record_id, args, user):
    return launch_task(
        'kadi.plugins.run_calculation',
        args=(plugin, record_id, args),
        user=user,
        keep=True,
        notify=True,
    )
