# pylint: disable=missing-function-docstring

from functools import partial

from flask import request

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.lib.db import update_object
from kadi.lib.utils import find_dict_in_list
from kadi.modules.permissions.core import permission_required
from kadi.modules.records.models import File, Record
from kadi.modules.records.schemas import FileSchema


api = partial(api.route, methods=['POST'])


@api('/records/<int:id>/files/edit')
@permission_required('update', 'record', 'id')
@scopes_required('record.update')
def edit_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(
        record,
        many=True,
        only=['id', 'name', 'mimetype', 'description'],
        partial=['name', 'mimetype', 'description'],
    )
    data = schema.load_or_400(request.get_json())

    ids = [file['id'] for file in data]
    files = record.active_files.filter(File.id.in_(ids))

    for file in files:
        file_data = find_dict_in_list(data, 'id', str(file.id))
        update_object(file, **file_data)

    db.session.commit()

    schema = FileSchema(record, many=True)
    files = schema.dump(files)

    return json_response(200, files)


@api('/records/<int:id>/files/delete')
@permission_required('update', 'record', 'id')
@scopes_required('record.update')
def delete_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(record, many=True, only=['id'])
    data = schema.load_or_400(request.get_json())

    ids = [file['id'] for file in data]
    files = record.active_files.filter(File.id.in_(ids))
    data = schema.dump(files)

    for file in files:
        file.delete()

    db.session.commit()

    return json_response(200, data)
