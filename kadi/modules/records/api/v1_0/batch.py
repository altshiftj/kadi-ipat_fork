from flask import request

from functools import partial

from kadi.api.blueprint import api
from kadi.api.util import json_response
from kadi.ext.db import db
from kadi.lib.util import find_dict_in_list
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.records.models import File, Record
from kadi.modules.records.schemas import FileSchema

api = partial(api.route, methods=['POST'])

@api('/records/<int:id>/files/edit')
@permission_required('update', 'record', 'id')
def edit_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(
        record,
        many=True,
        only=['id', 'name', 'mimetype', 'description'],
        required=['id'],
    )
    data = schema.load_or_400(request.get_json())

    ids = [file['id'] for file in data]
    files = record.active_files.filter(File.id.in_(ids))

    for file in files:
        file_data = find_dict_in_list(data, 'id', str(file.id))

        for key, value in file_data.items():
            setattr(file, key, value)
        db.session.add(file)
    db.session.commit()

    files = FileSchema(record, many=True).dump(files).data
    return json_response(200, files)

@api('/records/<int:id>/files/delete')
@permission_required('update', 'record', 'id')
def delete_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(record, many=True, only=['id'])
    data = schema.load_or_400(request.get_json())

    ids = [file['id'] for file in data]
    files = record.active_files.filter(File.id.in_(ids))
    data = schema.dump(files).data

    for file in files:
        file.delete()
    db.session.commit()

    return json_response(200, data)
