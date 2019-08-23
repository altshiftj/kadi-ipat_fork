from functools import partial

from flask import abort, current_app, request
from jinja2.filters import do_filesizeformat

from kadi.api.blueprint import api
from kadi.api.utils import json_response
from kadi.ext.db import db
from kadi.lib.exceptions import (
    KadiChecksumMismatchError,
    KadiFilesizeExceededError,
    KadiFilesizeMismatchError,
)
from kadi.modules.errors.utils import json_error_response
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.records.files import save_chunk
from kadi.modules.records.forms import ChunkMetaForm
from kadi.modules.records.models import Chunk, File, Record

api = partial(api.route, methods=['PUT'])

def _chunk_size_error():
    abort(json_error_response(
        413,
        description=('Maximum chunk size exceeded ({}).'
                     .format(do_filesizeformat(
                        current_app.config['MAX_CHUNKSIZE']))),
    ))

@api('/records/<int:record_id>/files/<uuid:file_id>')
@permission_required('update', 'record', 'record_id')
def upload_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_or_404(file_id)

    if file.record != record or file.state != 'uploading':
        abort(404)

    form = ChunkMetaForm(file, formdata=request.form, meta={'csrf': False})
    if not form.validate():
        abort(json_error_response(400, errors=form.errors))

    fsrc = request.files.get('file')
    if not fsrc:
        abort(json_error_response(400, description='Missing input file.'))

    max_chunksize = current_app.config['MAX_CHUNKSIZE']
    if max_chunksize is not None and form.size.data > max_chunksize:
        _chunk_size_error()

    file_size = file.active_chunks \
        .with_entities(db.func.sum(Chunk.size)) \
        .scalar()

    file_size = file_size if file_size is not None else 0

    max_filesize = current_app.config['MAX_FILESIZE']
    if max_filesize is not None and file_size + form.size.data > max_filesize:
        abort(json_error_response(
            413,
            description=('Maximum file size exceeded ({}).'
                         .format(do_filesizeformat(max_filesize))),
        ))

    try:
        save_chunk(
            file,
            fsrc,
            index=form.index.data,
            size=form.size.data,
            checksum=form.checksum.data if form.checksum.data else None,
        )
        return json_response(200)
    except KadiFilesizeExceededError:
        _chunk_size_error()
    except KadiFilesizeMismatchError:
        abort(json_error_response(
            400,
            description='Chunk does not match supplied size.',
        ))
    except KadiChecksumMismatchError:
        abort(json_error_response(
            400,
            description='Chunk does not match supplied checksum.',
        ))
