from flask import request

from functools import partial

from kadi.api.blueprint import api
from kadi.api.util import json_response
from kadi.ext.db import db
from kadi.lib.common.api import change_role
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.permissions.schemas import GroupRoleSchema, UserRoleSchema
from kadi.modules.users.models import User

api = partial(api.route, methods=['PATCH'])

@api('/collections/<int:id>')
@permission_required('update', 'collection', 'id')
def edit_collection(id):
    collection = Collection.query.get_active_or_404(id)

    schema = CollectionSchema(
        collection=collection,
        exclude=['id'],
        required=[],
    )
    data = schema.load_or_400(request.get_json())

    for key, value in data.items():
        setattr(collection, key, value)
    db.session.add(collection)
    db.session.commit()

    collection = CollectionSchema().dump(collection).data
    return json_response(200, collection)

@api('/collections/<int:collection_id>/roles/users/<int:user_id>')
@permission_required('permissions', 'collection', 'collection_id')
def change_collection_user_role(collection_id, user_id):
    collection = Collection.query.get_active_or_404(collection_id)
    user = User.query.get_or_404(user_id)

    schema = UserRoleSchema(only=['role.name'])
    data = schema.load_or_400(request.get_json())

    return change_role(user, collection, data['role']['name'])

@api('/collections/<int:collection_id>/roles/groups/<int:group_id>')
@permission_required('permissions', 'collection', 'collection_id')
def change_collection_group_role(collection_id, group_id):
    collection = Collection.query.get_active_or_404(collection_id)
    group = Group.query.get_active_or_404(group_id)

    schema = GroupRoleSchema(only=['role.name'])
    data = schema.load_or_400(request.get_json())

    return change_role(group, collection, data['role']['name'])
