from flask import jsonify, request

from functools import partial

from kadi.api.blueprint import api
from kadi.ext.db import db
from kadi.lib.common.api import change_role
from kadi.lib.schemas import load_or_400
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema, UserRoleSchema
from kadi.modules.users.models import User

api = partial(api.route, methods=['PATCH'])

@api('/groups/<int:id>')
@permission_required('update', 'group', 'id')
def edit_group(id):
    group = Group.query.get_active_or_404(id)

    schema = GroupSchema(exclude=['id'], group=group)
    data = load_or_400(schema, request.get_json())

    for key, value in data.items():
        setattr(group, key, value)
    db.session.add(group)
    db.session.commit()

    group = GroupSchema().dump(group).data
    return jsonify(group), 200

@api('/groups/<int:group_id>/members/<int:user_id>')
@permission_required('members', 'group', 'group_id')
def change_group_member(group_id, user_id):
    group = Group.query.get_active_or_404(group_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=['role.name'])
    data = load_or_400(schema, request.get_json())

    return change_role(user, group, data['role']['name'])
