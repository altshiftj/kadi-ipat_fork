from flask import request

from functools import partial

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.lib.objects.api import change_role
from kadi.modules.accounts.models import User
from kadi.modules.errors.utils import json_error_response
from kadi.modules.groups.core import update_group
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import permission_required
from kadi.modules.permissions.schemas import UserRoleSchema


api = partial(api.route, methods=['PATCH'])


@api('/groups/<int:id>')
@permission_required('update', 'group', 'id')
@scopes_required('group.update')
def edit_group(id):
    group = Group.query.get_active_or_404(id)

    schema = GroupSchema(group=group, exclude=['id'], partial=True)
    data = schema.load_or_400(request.get_json())

    if not update_group(group, **data):
        return json_error_response(409, 'Error updating group.')

    db.session.commit()

    group = GroupSchema().dump(group)
    return json_response(200, group)


@api('/groups/<int:group_id>/members/<int:user_id>')
@permission_required('members', 'group', 'group_id')
@scopes_required('group.members')
def change_group_member(group_id, user_id):
    group = Group.query.get_active_or_404(group_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=['role.name'])
    data = schema.load_or_400(request.get_json())

    return change_role(user, group, data['role']['name'])
