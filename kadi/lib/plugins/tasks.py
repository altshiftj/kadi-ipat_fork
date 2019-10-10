from flask import current_app

from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.ext.plugin_engine import plugin_engine
from kadi.lib.tasks.models import Task
from kadi.modules.accounts.models import User
from kadi.modules.records.models import Record
from kadi.lib.revisions.utils import revision_context


def _mark_as_failed(task):
    db.session.rollback()
    task.state = 'failure'
    db.session.commit()
    return False


@celery.task(name='kadi.plugins.run_calculation', bind=True)
def run_calculation_task(self, plugin, record_id, args, **kwargs):
    if '_meta' not in kwargs or not kwargs['_meta']['keep_result']:
        return False

    with celery.flask_app.app_context():
        task = Task.query.get(self.request.id)

        if task.is_revoked:
            return False

        creator = User.query.get(kwargs['_meta']['creator'])
        plugin = plugin_engine.get_plugin(plugin)
        record = Record.query.get(record_id)

        try:
            with revision_context(creator):
                result = plugin.calculate(record, args, creator, task)

            if result is None:
                return _mark_as_failed(task)

            task.result = result
            db.session.commit()
            return True

        except Exception as e:
            current_app.logger.exception(e)
            return _mark_as_failed(task)
