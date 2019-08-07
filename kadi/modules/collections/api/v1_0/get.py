from functools import partial

from flask import request
from flask_login import login_required

from kadi.api.blueprint import api
from kadi.api.utils import create_pagination_data, json_response
from kadi.lib.common.api import get_selected_objects
from kadi.lib.common.objects import get_linked_objects
from kadi.lib.flask import request_args_to_dict, url_for
from kadi.modules.accounts.models import User
from kadi.modules.accounts.users import get_permitted_users
from kadi.modules.collections.collections import search_collections
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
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
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema

api = partial(api.route, methods=['GET'])

@api('/collections')
@login_required
def get_collections():
    args = request_args_to_dict(request.args, {
        'group': ([str], []),
        'sort': (str, 'relevance'),
        'query': (str, ''),
    })

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    per_page = 10 if per_page < 0 else per_page

    collections, total_collections = search_collections(
        query=args['query'],
        groups=args['group'],
        sort=args['sort'],
        page=page,
        per_page=per_page,
    )

    data = create_pagination_data(
        total_collections,
        page,
        per_page,
        'api.get_collections',
        **args,
    )

    collections = CollectionSchema(many=True).dump(collections).data
    data['items'] = collections

    data['_links'] = {
        'roles': url_for('api.get_collection_roles'),
    }

    data['_actions'] = {
        'new_collection': url_for('api.new_collection'),
    }

    return json_response(200, data)

@api('/collections/roles')
@login_required
def get_collection_roles():
    roles = RoleSchema.from_model(Collection).data
    return json_response(200, roles)

@api('/collections/<int:id>')
@permission_required('read', 'collection', 'id')
def get_collection(id):
    collection = Collection.query.get_active_or_404(id)
    collection = CollectionSchema().dump(collection).data

    return json_response(200, collection)

@api('/collections/<int:id>/records')
@permission_required('read', 'collection', 'id')
def get_collection_records(id):
    collection = Collection.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    records = get_linked_objects(Record, collection.records, linkable_only)
    schema = RecordSchema(many=True, collection=collection)
    records = schema.dump(records).data

    return json_response(200, records)

@api('/collections/<int:id>/groups')
@permission_required('read', 'collection', 'id')
def get_collection_groups(id):
    collection = Collection.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    groups = get_linked_objects(Group, collection.groups, linkable_only)
    schema = GroupSchema(many=True, collection=collection)
    groups = schema.dump(groups).data

    return json_response(200, groups)

@api('/collections/<int:id>/user_roles')
@permission_required('permissions', 'collection', 'id')
def get_collection_user_roles(id):
    collection = Collection.query.get_active_or_404(id)

    user_ids = get_permitted_users() \
        .filter(User.id != collection.creator.id) \
        .with_entities(User.id)

    user_roles = get_user_roles(
        'collection',
        object_ids=[id],
        user_ids=user_ids,
    )

    schema = UserRoleSchema(many=True, collection=collection)
    user_roles = schema.from_query(user_roles).data
    return json_response(200, user_roles)

@api('/collections/<int:id>/group_roles')
@permission_required('permissions', 'collection', 'id')
def get_collection_group_roles(id):
    collection = Collection.query.get_active_or_404(id)

    group_roles = get_group_roles('collection', object_id=id)
    schema = GroupRoleSchema(many=True, collection=collection)
    user_roles = schema.from_query(group_roles).data

    return json_response(200, user_roles)

@api('/collections/select')
@login_required
def select_collections():
    return get_selected_objects(Collection)
