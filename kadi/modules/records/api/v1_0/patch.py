from flask import request

from functools import partial

from kadi.api.blueprint import api
from kadi.api.util import json_response
from kadi.ext.db import db
from kadi.lib.common.api import change_role
from kadi.modules.groups.models import Group
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema, UserRoleSchema
from kadi.modules.records.models import File, Record
from kadi.modules.records.schemas import FileSchema, RecordSchema
from kadi.modules.users.models import User

api = partial(api.route, methods=['PATCH'])

@api('/records/<int:id>')
@permission_required('update', 'record', 'id')
def edit_record(id):
    record = Record.query.get_active_or_404(id)

    schema = RecordSchema(record=record, exclude=['id'], required=[])
    data = schema.load_or_400(request.get_json())

    for key, value in data.items():
        setattr(record, key, value)
    db.session.add(record)
    db.session.commit()

    record = RecordSchema().dump(record).data
    return json_response(200, record)

@api('/records/<int:record_id>/roles/users/<int:user_id>')
@permission_required('permissions', 'record', 'record_id')
def change_record_user_role(record_id, user_id):
    record = Record.query.get_active_or_404(record_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=['role.name'])
    data = schema.load_or_400(request.get_json())

    return change_role(user, record, data['role']['name'])

@api('/records/<int:record_id>/roles/groups/<int:group_id>')
@permission_required('permissions', 'record', 'record_id')
def change_record_group_role(record_id, group_id):
    record = Record.query.get_active_or_404(record_id)
    group = Group.query.get_active_or_404(group_id)

    schema = GroupRoleSchema(only=['role.name'])
    data = schema.load_or_400(request.get_json())

    return change_role(group, record, data['role']['name'])

@api('/records/<int:record_id>/files/<uuid:file_id>')
@permission_required('update', 'record', 'record_id')
def edit_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    schema = FileSchema(
        record,
        only=['name', 'mimetype', 'description'],
        required=[],
    )
    data = schema.load_or_400(request.get_json())

    for key, value in data.items():
        setattr(file, key, value)
    db.session.add(file)
    db.session.commit()

    file = FileSchema(record).dump(file).data
    return json_response(200, file)
