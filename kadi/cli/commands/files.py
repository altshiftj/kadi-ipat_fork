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
import glob
import os
import re
import shutil

import click
from flask import current_app

from kadi.cli.main import kadi
from kadi.cli.utils import danger
from kadi.cli.utils import echo
from kadi.cli.utils import ensure_not_prod
from kadi.cli.utils import success
from kadi.cli.utils import warning
from kadi.ext.db import db
from kadi.lib.storage.core import create_storage
from kadi.lib.tasks.models import Task
from kadi.modules.records.files import remove_files
from kadi.modules.records.models import File


@kadi.group()
def files():
    """Utility commands for local file management."""


def _onerror(function, path, excinfo):
    danger("Error deleting {}: {}".format(path, str(excinfo[1])))


@files.command()
@click.option("--i-am-sure", is_flag=True)
@ensure_not_prod()
def clean(i_am_sure):
    """Remove all files in the configured local storage paths.

    Besides the record files stored in STORAGE_PATH, this command will also delete all
    general user uploads stored in UPLOADS_PATH.

    Cannot be used in production environments.
    """
    storage_path = current_app.config["STORAGE_PATH"]
    uploads_path = current_app.config["UPLOADS_PATH"]

    if not i_am_sure:
        warning(
            "This will remove all data in '{}' and '{}'. If you are sure you want to do"
            " this, use the flag --i-am-sure.".format(storage_path, uploads_path)
        )
        return

    shutil.rmtree(storage_path, onerror=_onerror)
    shutil.rmtree(uploads_path, onerror=_onerror)

    success("Storage cleaned successfully.")


def _collect_files():
    """Collect all files and chunks from the file system and database.

    The files and chunks will be returned in the following form:

    "<file_id>": {
        "object": <file_object>, # Can be None
        "path": "<storage_path>", # Can be None
        "chunks": {
            "<chunk_index>": {
                "object": <chunk_object>, # Can be None
                "path": "<storage_path>", # Can be None
            }
        },
    }
    """
    files = {}

    # Collect all information about files and chunks from the file system.
    filename_re = re.compile(
        "^([0-9a-f]{{2}}{sep}[0-9a-f]{{2}}{sep}[0-9a-f]{{2}}{sep}[0-9a-f]{{2}}"
        "-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{12}})(-[0-9]+)?$".format(
            sep=os.sep
        )
    )

    storage_path = current_app.config["STORAGE_PATH"]
    search_path = os.path.join(storage_path, "**", "*")

    for item in glob.iglob(search_path, recursive=True):
        if os.path.isfile(item):
            filename = os.path.relpath(item, storage_path)

            match = filename_re.match(filename)
            # This should normally not happen, but we check for it just in case.
            if match is None:
                warning("Ignoring unexpected data '{}'.".format(item))
                continue

            file_id = match.group(1).replace(os.sep, "")

            if file_id not in files:
                files[file_id] = {"object": None, "path": None, "chunks": {}}

            # Matched a file.
            if match.group(2) is None:
                files[file_id]["path"] = item

            # Matched a chunk.
            else:
                index = int(match.group(2)[1:])
                files[file_id]["chunks"][index] = {"object": None, "path": item}

    # Not add all information about files and chunks from the database.
    for file in File.query.filter_by(storage_type="local"):
        file_id = str(file.id)

        if file_id not in files:
            files[file_id] = {"object": None, "path": None, "chunks": {}}

        files[file_id]["object"] = file

        for chunk in file.chunks:
            if chunk.index not in files[file_id]["chunks"]:
                files[file_id]["chunks"][chunk.index] = {"object": None, "path": None}

            files[file_id]["chunks"][chunk.index]["object"] = chunk

    return files


def _resolve_inconsistency(data, resolve=False, verbose=True, msg=None):
    if verbose and msg is not None:
        echo(msg)

    if resolve:
        if isinstance(data, str):
            if verbose:
                echo("Deleting data...")

            storage = create_storage()
            storage.delete(data)
            storage.remove_empty_parent_dirs(data, num_dirs=3)
        else:
            if verbose:
                echo("Deleting file object and corresponding data...")

            remove_files(data)


@files.command()
@click.option(
    "-r",
    "--resolve",
    is_flag=True,
    help="Automatically resolve all inconsistencies by removing all inconsistent data"
    " from the database and/or the file storage.",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Print information about any inconsistent data.",
)
def check(resolve, verbose):
    """Check the configured local storage path for inconsistencies.

    Each file or chunk that matches the pattern of locally stored files will be checked
    for existence in the database, while each file and chunk from the database will be
    checked for the corresponding data in the file storage, taking into account the
    different states a file can be in.

    Should only be run while the application and celery are not running.
    """
    files = _collect_files()
    num_inconsistencies = 0

    for file_id, file_dict in files.items():
        file = file_dict["object"]
        file_path = file_dict["path"]

        # The file exists in the database.
        if file is not None:
            # If an active file exists in storage, we validate it's integrity by
            # verifying it's size and checksum. Otherwise there is an inconsistency.
            if file.state == "active":
                if file_path is not None:
                    try:
                        storage = create_storage()
                        storage.validate_size(file_path, file.size)
                        storage.verify_checksum(file_path, file.checksum)
                    except Exception:
                        num_inconsistencies += 1
                        _resolve_inconsistency(
                            file,
                            resolve=resolve,
                            verbose=verbose,
                            msg="> Mismatched size or checksum for active file object"
                            " with ID '{}' and path '{}'.".format(file_id, file_path),
                        )
                else:
                    num_inconsistencies += 1
                    _resolve_inconsistency(
                        file,
                        resolve=resolve,
                        verbose=verbose,
                        msg="> Found orphaned active file object with ID '{}'.".format(
                            file_id
                        ),
                    )

            # Inactive files will be handled by the periodic file cleanup task
            # eventually.
            elif file.state == "inactive":
                pass

            # Deleted file objects should not have any data associated with them
            # anymore.
            elif file.state == "deleted" and file_path is not None:
                num_inconsistencies += 1
                _resolve_inconsistency(
                    file,
                    resolve=resolve,
                    verbose=verbose,
                    msg="> Found deleted file object with ID '{}' and path"
                    " '{}'.".format(str(file.id), file_path),
                )

            # Uploading file objects should not have any data associated with them yet.
            elif file.state == "uploading" and file_path is not None:
                num_inconsistencies += 1
                _resolve_inconsistency(
                    file,
                    resolve=resolve,
                    verbose=verbose,
                    msg="> Found {} file object with ID '{}' and path '{}'.".format(
                        file.state, file_id, file_path
                    ),
                )

            # If a file object is still processing, check if the task is still pending.
            # In case it is, it is up to the task to decide if the processing should
            # complete or not, otherwise the task may have been canceled forcefully.
            elif file.state == "processing":
                task = Task.query.filter(
                    Task.name == "kadi.records.merge_chunks",
                    Task.arguments["args"][0].astext == file_id,
                ).first()

                if task.state != "pending":
                    num_inconsistencies += 1
                    _resolve_inconsistency(
                        file,
                        resolve=resolve,
                        verbose=verbose,
                        msg="> Found processing file object with ID '{}' and"
                        " non-pending task.".format(file_id),
                    )

                    if resolve:
                        # Attempt to revoke the task as well.
                        task.revoke()

            # For temporary files we only check if the data exists in storage.
            elif file.state == "temporary" and file_path is None:
                num_inconsistencies += 1
                _resolve_inconsistency(
                    file,
                    resolve=resolve,
                    verbose=verbose,
                    msg="> Found orphaned temporary file object with ID '{}'.".format(
                        file_id
                    ),
                )

        # The file only exists in the file storage.
        elif file_path is not None:
            num_inconsistencies += 1
            _resolve_inconsistency(
                file_path,
                resolve=resolve,
                verbose=verbose,
                msg="> Found orphaned file data with path '{}'.".format(file_path),
            )

        # We always check for any orphaned chunks, no matter the state of the file in
        # either database or file storage. This also handles the case of chunks of a
        # file only existing in the file storage.
        for chunk_index, chunk_dict in file_dict["chunks"].items():
            chunk = chunk_dict["object"]
            chunk_path = chunk_dict["path"]

            # Found chunk data in the file system without corresponding chunk object in
            # the database.
            if chunk is None and chunk_path is not None:
                num_inconsistencies += 1
                # This still works even if the chunk data was deleted in a previous step
                # already.
                _resolve_inconsistency(
                    chunk_path,
                    resolve=resolve,
                    verbose=verbose,
                    msg="> Found orphaned chunk data with path '{}'.".format(
                        chunk_path
                    ),
                )

            # Found a chunk object in the database without corresponding chunk data in
            # the file system.
            elif chunk is not None and chunk.state == "active" and chunk_path is None:
                num_inconsistencies += 1
                if verbose:
                    echo(
                        "> Found orphaned chunk object for file with ID '{}' with index"
                        " '{}'.".format(file_id, chunk_index)
                    )

                if resolve:
                    if verbose:
                        echo("Deleting chunk object...")

                    # This still works even if the chunk object was deleted in a
                    # previous step already.
                    db.session.delete(chunk)

        if resolve:
            db.session.commit()

    success("Files checked successfully.")

    if not resolve:
        msg = "Found {} {}.".format(
            num_inconsistencies,
            "inconsistencies" if num_inconsistencies != 1 else "inconsistency",
        )

        if num_inconsistencies > 0:
            warning(msg)

            if verbose:
                echo("Rerun with -r to automatically resolve all inconsistencies.")
            else:
                echo(
                    "Rerun with -v to get more information or with -r to automatically"
                    " resolve all inconsistencies."
                )
        else:
            echo(msg)
    else:
        success("Inconsistencies resolved successfully.")
