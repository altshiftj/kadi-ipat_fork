from functools import partial

from flask import jsonify, request

from kadi.api.blueprint import api
from kadi.ext.db import db
from kadi.lib.common.api import add_object_link, add_role
from kadi.lib.schemas import load_or_400
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.groups import create_group
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema
from kadi.modules.users.models import User

api = partial(api.route, methods=['POST'])

@api('/groups')
@permission_required('create', 'group', None)
def new_group():
    schema = GroupSchema(exclude=['id'])
    data = load_or_400(schema, request.get_json())

    group = create_group(**data)
    db.session.commit()

    group = GroupSchema().dump(group).data
    return jsonify(group), 201

@api('/groups/<int:id>/records')
@permission_required('link', 'group', 'id')
def add_group_record(id):
    group = Group.query.get_active_or_404(id)

    data = load_or_400(RecordSchema(), request.get_json())
    record = Record.query.get_active_or_404(data['id'])

    return add_object_link(group.records, record)

@api('/groups/<int:id>/collection')
@permission_required('link', 'group', 'id')
def add_group_collection(id):
    group = group.query.get_active_or_404(id)

    data = load_or_400(CollectionSchema(), request.get_json())
    collection = Collection.query.get_active_or_404(data['id'])

    return add_object_link(group.collections, collection)

@api('/groups/<int:id>/members')
@permission_required('members', 'group', 'id')
def add_group_member(id):
    group = Group.query.get_active_or_404(id)

    schema = UserRoleSchema(only=['user.id', 'role.name'])
    data = load_or_400(schema, request.get_json())
    user = User.query.get_or_404(data['user']['id'])

    return add_role(user, group, data['role']['name'])
