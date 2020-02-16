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


import shutil

import click
from flask import current_app

from kadi.cli.main import kadi
from kadi.cli.utils import echo, ensure_not_prod, danger, success, warning
from kadi.lib.storage.core import create_filepath, create_storage
from kadi.lib.exceptions import KadiChecksumMismatchError
from kadi.lib.tasks.models import Task
from kadi.modules.records.models import File


@kadi.group()
def files():
    """Utility commands for local file management."""


def _onerror(function, path, excinfo):
    danger('Error deleting {}: {}'.format(path, str(excinfo[1])))


@files.command()
@click.option('--i-am-sure', is_flag=True)
@ensure_not_prod()
def remove(i_am_sure):
    """Remove all files in the configured local storage paths."""
    storage_path = current_app.config['STORAGE_PATH']
    uploads_path = current_app.config['UPLOADS_PATH']

    if not i_am_sure:
        warning("This will remove all data in '{}' and '{}'. If you are sure"
                " you want to do this, use the flag --i-am-sure."
                .format(storage_path, uploads_path))
        return

    shutil.rmtree(storage_path, onerror=_onerror)
    shutil.rmtree(uploads_path, onerror=_onerror)

    success('Storage cleaned')


@files.command()
def check():
    """Check all files in the configured local storage paths.

    Will verify the integrity of all active files by verifying their checksum
    and also check the status of tasks of processing files.
    """
    files = File.query.filter(
        File.state == 'active',
        File.storage_type == 'local',
    )

    num_files = files.count()
    echo('{} total active file(s) found'.format(files.count()))

    if num_files > 0:
        echo('Verifying integrity...')

        storage = create_storage()
        for file in files:
            filepath = create_filepath(str(file.id))

            try:
                storage.verify_checksum(filepath, file.checksum)
            except KadiChecksumMismatchError:
                danger(
                    "Checksum mismatch for file {} ('{}', {} Bytes, md5:{},"
                    " last modified {})\n"
                    .format(
                        file.id,
                        file.name,
                        file.size,
                        file.checksum,
                        file.last_modified,
                    )
                )

    success('Done\n')

    files = File.query.filter(
        File.state == 'processing',
        File.storage_type == 'local',
    )

    num_files = files.count()
    echo('{} total processing file(s) found'.format(num_files))

    if num_files > 0:
        echo('Checking tasks...')

        for file in files:
            task = Task.query.filter(
                Task.name == 'kadi.records.merge_chunks',
                Task.arguments['args'][0].astext == str(file.id),
            ).first()

            warning(
                "File {} (created at {})\nTask {} ('{}', {}%, created at {})\n"
                .format(
                    file.id,
                    file.created_at,
                    task.id,
                    task.state,
                    task.progress,
                    task.created_at,
                )
            )

    success('Done')
