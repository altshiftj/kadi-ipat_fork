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
# pylint: disable=missing-function-docstring
from functools import partial

from flask import abort
from flask import current_app
from flask import request
from flask_login import current_user
from jinja2.filters import do_filesizeformat

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import json_response
from kadi.lib.exceptions import KadiChecksumMismatchError
from kadi.lib.exceptions import KadiFilesizeExceededError
from kadi.lib.exceptions import KadiFilesizeMismatchError
from kadi.modules.errors.utils import json_error_response
from kadi.modules.permissions.core import permission_required
from kadi.modules.records.files import check_max_record_size
from kadi.modules.records.files import check_user_quota
from kadi.modules.records.files import save_chunk
from kadi.modules.records.forms import ChunkMetaForm
from kadi.modules.records.models import Chunk
from kadi.modules.records.models import File
from kadi.modules.records.models import Record


api = partial(api.route, methods=["PUT"])


def _chunksize_exceeded():
    chunksize = current_app.config["FILE_CHUNKSIZE"]
    return json_error_response(
        413,
        description=(
            "Maximum chunk size exceeded ({}).".format(do_filesizeformat(chunksize))
        ),
    )


@api("/records/<int:record_id>/files/<uuid:file_id>")
@permission_required("update", "record", "record_id")
@scopes_required("record.update")
def upload_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_or_404(file_id)

    if (
        file.record != record
        or file.state != "uploading"
        or file.storage_type != "local"
    ):
        abort(404)

    form = ChunkMetaForm(file.chunk_count, meta={"csrf": False})

    if not form.validate():
        return json_error_response(400, errors=form.errors)

    chunksize = current_app.config["FILE_CHUNKSIZE"]
    if form.size.data > chunksize:
        return _chunksize_exceeded()

    filesize = file.active_chunks.with_entities(db.func.sum(Chunk.size)).scalar()

    filesize = filesize if filesize is not None else 0

    max_filesize = current_app.config["MAX_FILESIZE"]
    if max_filesize is not None and filesize > max_filesize:
        return json_error_response(
            413,
            description=(
                "Maximum file size exceeded ({}).".format(
                    do_filesizeformat(max_filesize)
                )
            ),
        )

    if not check_max_record_size(record, filesize):
        max_recordsize = current_app.config["MAX_RECORDSIZE"]
        return json_error_response(
            413,
            description=(
                "Maximum record size exceeded ({}).".format(
                    do_filesizeformat(max_recordsize)
                )
            ),
        )

    if not check_user_quota(current_user, filesize):
        user_quota = current_app.config["MAX_USER_STORAGE"]
        return json_error_response(
            413,
            description=(
                "Maximum user quota exceeded ({}).".format(
                    do_filesizeformat(user_quota)
                )
            ),
        )

    try:
        save_chunk(
            file=file,
            file_object=request.files[form.file.name],
            index=form.index.data,
            size=form.size.data,
            checksum=form.checksum.data if form.checksum.data else None,
        )
        return json_response(200)

    except KadiFilesizeExceededError:
        return _chunksize_exceeded()

    except KadiFilesizeMismatchError:
        return json_error_response(
            400, description="Chunk does not match supplied size."
        )

    except KadiChecksumMismatchError:
        return json_error_response(
            400, description="Chunk does not match supplied checksum."
        )
