from functools import partial

from flask import request
from flask_login import current_user, login_required

from kadi.api.blueprint import api
from kadi.api.utils import create_pagination_data, json_response
from kadi.lib.db.revisions import ObjectRevisionSchema, Revision
from kadi.lib.flask import paginated_request_data, url_for
from kadi.lib.objects.api import get_selected_objects
from kadi.lib.objects.utils import get_linked_objects
from kadi.modules.accounts.models import User
from kadi.modules.accounts.users import get_permitted_users
from kadi.modules.collections.collections import search_collections
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.permissions import (
    get_group_roles,
    get_permitted_objects,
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
    page, per_page = paginated_request_data()

    query = request.args.get('query', '')
    sort = request.args.get('sort', 'relevance')

    collections, total_collections = search_collections(
        query=query,
        sort=sort,
        page=page,
        per_page=per_page,
    )

    data = create_pagination_data(
        total_collections,
        page,
        per_page,
        'api.get_collections',
        query=query,
        sort=sort,
    )

    collections = CollectionSchema(many=True).dump(collections).data

    data['items'] = collections
    data['_links'] = {'roles': url_for('api.get_collection_roles')}
    data['_actions'] = {'new_collection': url_for('api.new_collection')}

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
@permission_required('read', 'collection', 'id')
def get_collection_user_roles(id):
    collection = Collection.query.get_active_or_404(id)

    user_ids = get_permitted_users() \
        .filter(User.id != collection.creator.id) \
        .with_entities(User.id)

    user_roles = get_user_roles(
        'collection',
        object_id=id,
        user_ids=user_ids,
    )

    schema = UserRoleSchema(many=True, collection=collection)
    user_roles = schema.from_query(user_roles).data
    return json_response(200, user_roles)

@api('/collections/<int:id>/group_roles')
@permission_required('read', 'collection', 'id')
def get_collection_group_roles(id):
    collection = Collection.query.get_active_or_404(id)

    group_ids = get_permitted_objects(current_user, 'read', 'group') \
        .with_entities(Group.id)

    group_roles = get_group_roles(
        'collection',
        object_id=id,
        group_ids=group_ids,
    )

    schema = GroupRoleSchema(many=True, collection=collection)
    user_roles = schema.from_query(group_roles).data
    return json_response(200, user_roles)

@api('/collections/<int:id>/revisions')
@permission_required('read', 'collection', 'id')
def get_collection_revisions(id):
    collection = Collection.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    revisions = collection.revisions \
        .join(Revision) \
        .order_by(Revision.timestamp.desc()) \
        .paginate(page, per_page, False)

    data = create_pagination_data(
        revisions.total,
        page,
        per_page,
        'api.get_collection_revisions',
        id=collection.id,
    )

    schema = ObjectRevisionSchema(
        many=True,
        model=Collection,
        schema=CollectionSchema,
        api_endpoint='api.get_collection_revision',
        view_endpoint='collections.view_revision',
        endpoint_args={'collection_id': collection.id},
    )
    revisions = schema.dump(revisions.items).data
    data['items'] = revisions

    return json_response(200, data)

@api('/collections/<int:collection_id>/revisions/<int:revision_id>')
@permission_required('read', 'collection', 'collection_id')
def get_collection_revision(collection_id, revision_id):
    collection = Collection.query.get_active_or_404(collection_id)
    revision = Collection._revision_class.query.get_or_404(revision_id)

    if collection.id != revision.collection_id:
        abort(404)

    schema = ObjectRevisionSchema(
        model=Collection,
        schema=CollectionSchema,
        api_endpoint='api.get_collection_revision',
        view_endpoint='collections.view_revision',
        endpoint_args={'collection_id': collection.id},
    )
    revision = schema.dump(revision).data

    return json_response(200, revision)

@api('/collections/select')
@login_required
def select_collections():
    return get_selected_objects(Collection)
