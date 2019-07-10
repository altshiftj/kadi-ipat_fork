from functools import partial

from flask import abort, jsonify, request
from flask_login import login_required

from kadi.api.blueprint import api
from kadi.api.util import create_pagination_data
from kadi.lib.common.api import get_selected_objects
from kadi.lib.common.objects import get_linked_objects
from kadi.lib.flask import request_args_to_dict, url_for
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.models import Role
from kadi.modules.permissions.permissions import (
    get_group_roles,
    get_user_roles,
    permission_required,
)
from kadi.modules.permissions.schemas import (
    GroupRoleSchema,
    RoleSchema,
    UserRoleSchema,
)
from kadi.modules.records.files import (
    get_archive_contents,
    get_preview_type,
    preview_file,
)
from kadi.modules.records.models import File, Record
from kadi.modules.records.records import search_records
from kadi.modules.records.schemas import (
    FileSchema,
    RecordSchema,
)
from kadi.modules.users.models import User
from kadi.modules.users.users import get_active_users

api = partial(api.route, methods=['GET'])

@api('/records')
@login_required
def get_records():
    args = request_args_to_dict(request.args, {
        'group': ([str], []),
        'mimetype': ([str], []),
        'sort': (str, 'relevance'),
        'query': (str, ''),
    })

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    per_page = 10 if per_page < 0 else per_page

    records, total_records = search_records(
        query=args['query'],
        groups=args['group'],
        mimetypes=args['mimetype'],
        sort=args['sort'],
        page=page,
        per_page=per_page,
    )

    data = create_pagination_data(
        total_records,
        page,
        per_page,
        'api.get_records',
        **args,
    )

    records = RecordSchema(many=True).dump(records).data
    data['items'] = records

    data['_links'] = {
        'roles': url_for('api.get_record_roles'),
    }

    data['_actions'] = {
        'new_collection': url_for('api.new_record'),
    }

    return jsonify(data), 200

@api('/records/roles')
@login_required
def get_record_roles():
    roles = RoleSchema.from_model(Record).data
    return jsonify(roles), 200

@api('/records/<int:id>')
@permission_required('read', 'record', 'id')
def get_record(id):
    record = Record.query.get_active_or_404(id)
    record = RecordSchema().dump(record).data
    return jsonify(record), 200

@api('/records/<int:id>/collections')
@permission_required('read', 'record', 'id')
def get_record_collections(id):
    record = Record.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    collections = get_linked_objects(
        Collection,
        record.collections,
        linkable_only,
    )
    schema = CollectionSchema(many=True, record=record)
    collections = schema.dump(collections).data

    return jsonify(collections), 200

@api('/records/<int:id>/groups')
@permission_required('read', 'record', 'id')
def get_record_groups(id):
    record = Record.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    groups = get_linked_objects(Group, record.groups, linkable_only)
    schema = GroupSchema(many=True, record=record)
    groups = schema.dump(groups).data

    return jsonify(groups), 200

@api('/records/<int:id>/user_roles')
@permission_required('permissions', 'record', 'id')
def get_record_user_roles(id):
    record = Record.query.get_active_or_404(id)

    user_ids = get_active_users() \
        .filter(User.id != record.creator.id) \
        .with_entities(User.id)
    user_roles = get_user_roles('record', object_ids=[id], user_ids=user_ids)

    schema = UserRoleSchema(many=True, record=record)
    user_roles = schema.from_query(user_roles).data
    return jsonify(user_roles), 200

@api('/records/<int:id>/group_roles')
@permission_required('permissions', 'record', 'id')
def get_record_group_roles(id):
    record = Record.query.get_active_or_404(id)

    group_roles = get_group_roles('record', object_id=id)

    schema = GroupRoleSchema(many=True, record=record)
    group_roles = schema.from_query(group_roles).data
    return jsonify(group_roles), 200

@api('/records/<int:id>/files')
@permission_required('read', 'record', 'id')
def get_files(id):
    record = Record.query.get_active_or_404(id)

    files = record.active_files.order_by(File.created_at.asc())
    schema = FileSchema(record, many=True)
    files = schema.dump(files).data

    return jsonify(files), 200

@api('/records/<int:record_id>/files/<uuid:file_id>')
@permission_required('read', 'record', 'record_id')
def get_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    schema = FileSchema(record)
    file = schema.dump(file).data

    return jsonify(file), 200

@api('/records/<int:record_id>/files/<uuid:file_id>/preview')
@permission_required('read', 'record', 'record_id')
def get_file_preview(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    preview_type = get_preview_type(file)
    payload = {'type': preview_type}

    if preview_type == 'image':
        payload['data'] = url_for(
            'records.preview_file',
            record_id=record.id,
            file_id=file.id,
            _external=True,
        )
        return jsonify(payload), 200
    elif preview_type == 'archive':
        payload['data'] = get_archive_contents(file)
        return jsonify(payload), 200

    abort(404)

@api('/records/select')
@login_required
def select_records():
    return get_selected_objects(Record)
