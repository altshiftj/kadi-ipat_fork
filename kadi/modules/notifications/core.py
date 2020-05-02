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

from kadi.ext.db import db
from kadi.lib.tasks.models import Task
from kadi.modules.records.models import File


def create_notification(notification):
    """Create a notification suitable for presenting it to a client.

    :param notification: A :class:`.Notification` object, currently only of
        type ``'task_status'``.
    :return: A tuple containing the title and the HTML body of the
        notification.
    """
    title = 'Information'
    body = notification.name

    if notification.name == 'task_status':
        task = Task.query.get(notification.data['task_id'])

        if task.name == 'kadi.records.package_files':
            title = 'Packaging files'

            if task.state == 'running':
                body = render_template(
                    'notifications/snippets/packaging_files_running.html',
                    progress=task.progress,
                )
            elif task.state == 'success':
                file = File.query.get(task.result['file_id'])

                if not file or file.record.state != 'active':
                    body = 'The download link has expired.'
                else:
                    body = render_template(
                        'notifications/snippets/packaging_files_success.html',
                        file=file,
                    )
            else:
                body = 'Error while packaging files.'

        elif task.name == 'kadi.plugins.run_calculation':
            title = "'{}'".format(task.arguments['args'][0])

            if task.state == 'running':
                body = render_template(
                    'notifications/snippets/calculation_running.html',
                    progress=task.progress,
                )
            elif task.state == 'success':
                body = render_template(
                    'notifications/snippets/calculation_success.html',
                    record=task.arguments['args'][1],
                )
            else:
                body = 'Error while running calculation.'

        if task.state == 'pending':
            body = 'Waiting for available resources...'

        title = "{} ({})".format(title, task.state.capitalize())

    return title, body


def dismiss_notification(notification, revoke_tasks=True):
    """Dismiss a notification.

    :param notification: The :class:`.Notification` to dismiss.
    :param revoke_tasks: (optional) If ``True`` and if the given notification
        is of type ``'task_status'``, the respective task will be revoked as
        well.
    """
    if revoke_tasks and notification.name == 'task_status':
        task = Task.query.get(notification.data['task_id'])
        task.revoke()

    db.session.delete(notification)
