from flask import request

from functools import partial

from kadi.api.blueprint import api
from kadi.api.util import json_response
from kadi.ext.db import db
from kadi.lib.common.api import change_role
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.permissions.schemas import UserRoleSchema
from kadi.modules.users.models import User

api = partial(api.route, methods=['PATCH'])

@api('/groups/<int:id>')
@permission_required('update', 'group', 'id')
def edit_group(id):
    group = Group.query.get_active_or_404(id)

    schema = GroupSchema(group=group, exclude=['id'], required=[])
    data = schema.load_or_400(request.get_json())

    for key, value in data.items():
        setattr(group, key, value)
    db.session.add(group)
    db.session.commit()

    group = GroupSchema().dump(group).data
    return json_response(200, group)

@api('/groups/<int:group_id>/members/<int:user_id>')
@permission_required('members', 'group', 'group_id')
def change_group_member(group_id, user_id):
    group = Group.query.get_active_or_404(group_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=['role.name'])
    data = schema.load_or_400(request.get_json())

    return change_role(user, group, data['role']['name'])
