from functools import partial

from flask import jsonify, request
from flask_login import login_required

from kadi.api.blueprint import api
from kadi.api.util import create_pagination_data
from kadi.lib.common.api import get_selected_objects
from kadi.lib.common.objects import get_linked_objects
from kadi.lib.flask import request_args_to_dict, url_for
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.groups import search_groups
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.models import Role
from kadi.modules.permissions.permissions import (
    get_user_roles,
    permission_required,
)
from kadi.modules.permissions.schemas import (
    RoleSchema,
    UserRoleSchema,
)
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema
from kadi.modules.users.models import User
from kadi.modules.users.users import get_active_users

api = partial(api.route, methods=['GET'])

@api('/groups')
@login_required
def get_groups():
    args = request_args_to_dict(request.args, {
        'sort': (str, 'relevance'),
        'query': (str, ''),
    })

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    per_page = 10 if per_page < 0 else per_page

    groups, total_groups = search_groups(
        query=args['query'],
        sort=args['sort'],
        page=page,
        per_page=per_page,
    )

    data = create_pagination_data(
        total_groups,
        page,
        per_page,
        'api.get_groups',
        **args,
    )

    groups = GroupSchema(many=True).dump(groups).data
    data['items'] = groups

    data['_links'] = {
        'roles': url_for('api.get_group_roles'),
    }

    data['_actions'] = {
        'new_collection': url_for('api.new_group'),
    }

    return jsonify(data), 200

@api('/groups/roles')
@login_required
def get_group_roles():
    roles = RoleSchema.from_model(Group).data
    return jsonify(roles), 200

@api('/groups/<int:id>')
@permission_required('read', 'group', 'id')
def get_group(id):
    group = Group.query.get_active_or_404(id)
    group = GroupSchema().dump(group).data
    return jsonify(group), 200

@api('/groups/<int:id>/records')
@permission_required('read', 'group', 'id')
def get_group_records(id):
    group = Group.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    records = get_linked_objects(Record, group.records, linkable_only)
    schema = RecordSchema(many=True, group=group)
    records = schema.dump(records).data

    return jsonify(records), 200

@api('/groups/<int:id>/collections')
@permission_required('read', 'group', 'id')
def get_group_collections(id):
    group = Group.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    collections = get_linked_objects(
        Collection,
        group.collections,
        linkable_only,
    )
    schema = CollectionSchema(many=True, group=group)
    collections = schema.dump(collections).data

    return jsonify(collections), 200

@api('/groups/<int:id>/members')
@permission_required('read', 'group', 'id')
def get_group_members(id):
    group = Group.query.get_active_or_404(id)

    user_ids = get_active_users() \
        .filter(User.id != group.creator.id) \
        .with_entities(User.id)
    user_roles = get_user_roles('group', object_ids=[id], user_ids=user_ids)

    schema = UserRoleSchema(many=True, group=group)
    groups = schema.from_query(user_roles).data
    return jsonify(groups), 200

@api('/groups/select')
@login_required
def select_groups():
    return get_selected_objects(Group)
