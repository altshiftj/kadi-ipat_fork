from functools import partial

from flask import abort, jsonify, request
from flask_login import current_user

from kadi.api.blueprint import api
from kadi.ext.db import db
from kadi.lib.common.api import add_object_link, add_role
from kadi.lib.schemas import load_or_400
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.errors.errors import json_error_response
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema, UserRoleSchema
from kadi.modules.records.models import Record
from kadi.modules.records.records import create_record
from kadi.modules.records.schemas import FileSchema, RecordSchema
from kadi.modules.records.tasks import create_archive_task
from kadi.modules.tasks.models import Task
from kadi.modules.tasks.tasks import launch_user_task
from kadi.modules.users.models import User

api = partial(api.route, methods=['POST'])

@api('/records')
@permission_required('create', 'record', None)
def new_record():
    schema = RecordSchema(exclude=['id'])
    data = load_or_400(schema, request.get_json())

    record = create_record(**data)
    db.session.commit()

    record = RecordSchema().dump(record).data
    return jsonify(record), 201

@api('/records/<int:id>/collections')
@permission_required('link', 'record', 'id')
def add_record_collection(id):
    record = Record.query.get_active_or_404(id)

    schema = CollectionSchema(only=['id'])
    data = load_or_400(CollectionSchema(), request.get_json())
    collection = Collection.query.get_active_or_404(data['id'])

    return add_object_link(record.collections, collection)

@api('/records/<int:id>/groups')
@permission_required('link', 'record', 'id')
def add_record_group(id):
    record = Record.query.get_active_or_404(id)

    schema = GroupSchema(only=['id'])
    data = load_or_400(schema, request.get_json())
    group = Group.query.get_active_or_404(data['id'])

    return add_object_link(record.groups, group)

@api('/records/<int:id>/roles/users')
@permission_required('permissions', 'record', 'id')
def add_record_user_role(id):
    record = Record.query.get_active_or_404(id)

    schema = UserRoleSchema(only=['user.id', 'role.name'])
    data = load_or_400(schema, request.get_json())
    user = User.query.get_or_404(data['user']['id'])

    return add_role(user, record, data['role']['name'])

@api('/records/<int:id>/roles/groups')
@permission_required('permissions', 'record', 'id')
def add_record_group_role(id):
    record = Record.query.get_active_or_404(id)

    schema = GroupRoleSchema(only=['group.id', 'role.name'])
    data = load_or_400(schema, request.get_json())
    group = Group.query.get_active_or_404(data['group']['id'])

    return add_role(group, record, data['role']['name'])

@api('/records/<int:id>/files/download')
@permission_required('read', 'record', 'id')
def download_record_files(id):
    record = Record.query.get_active_or_404(id)

    task = Task.query.filter(
        Task.name == create_archive_task.name,
        Task.creator == current_user,
        Task.state.in_(['pending', 'running']),
    ).first()

    if task:
        # Stop client from starting more than one packaging task.
        abort(json_error_response(
            429,
            description='A packaging task is already running',
        ))

    schema = FileSchema(record, many=True, only=('id',))
    data = load_or_400(schema, request.get_json())
    ids = [file['id'] for file in data]

    task = launch_user_task(
        create_archive_task.name,
        args=(record.id, ids),
        description='Packaging files for download',
        notify_user=True,
    )

    # In case the message queue is not running.
    if not task:
        return jsonify(), 503

    return jsonify(), 202
