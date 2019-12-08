from functools import partial

from flask import abort, request
from flask_login import current_user, login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import (
    create_pagination_data,
    json_response,
    scopes_required,
)
from kadi.lib.flask import download_string, paginated_request_data, url_for
from kadi.lib.objects.api import get_selected_objects
from kadi.lib.objects.utils import get_linked_objects
from kadi.lib.revisions.models import Revision
from kadi.lib.revisions.schemas import ObjectRevisionSchema
from kadi.modules.accounts.models import User
from kadi.modules.accounts.users import get_permitted_users
from kadi.modules.collections.core import get_export_data, search_collections
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import (
    get_permitted_objects,
    permission_required,
)
from kadi.modules.permissions.schemas import (
    GroupRoleSchema,
    RoleSchema,
    UserRoleSchema,
)
from kadi.modules.permissions.utils import get_group_roles, get_user_roles
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=['GET'])


@api('/collections')
@login_required
@scopes_required('collection.read')
def get_collections():
    page, per_page = paginated_request_data()

    query = request.args.get('query', '')
    sort = request.args.get('sort', 'relevance')
    tags = request.args.getlist('tag')

    collections, total_collections = search_collections(
        query=query,
        sort=sort,
        tags=tags,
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
        tag=tags,
    )

    collections = CollectionSchema(many=True).dump(collections)

    data['items'] = collections
    data['_links'] = {'roles': url_for('api.get_collection_roles')}
    data['_actions'] = {'new_collection': url_for('api.new_collection')}

    return json_response(200, data)


@api('/collections/roles')
@login_required
def get_collection_roles():
    roles = RoleSchema.dump_from_model(Collection)
    return json_response(200, roles)


@api('/collections/<int:id>')
@permission_required('read', 'collection', 'id')
@scopes_required('collection.read')
def get_collection(id):
    collection = Collection.query.get_active_or_404(id)
    collection = CollectionSchema().dump(collection)
    return json_response(200, collection)


@api('/collections/<int:id>/export/<export_type>')
@permission_required('read', 'collection', 'id')
@scopes_required('collection.read')
def download_collection_export(id, export_type):
    collection = Collection.query.get_active_or_404(id)
    data = get_export_data(collection, export_type)

    if export_type == 'json':
        filename = collection.identifier + '.json'
        mimetype = 'application/json'
    else:
        abort(404)

    return download_string(data, filename, mimetype)


@api('/collections/<int:id>/records')
@permission_required('read', 'collection', 'id')
@scopes_required('collection.read')
def get_collection_records(id):
    collection = Collection.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    records = get_linked_objects(Record, collection.records, linkable_only)
    records = RecordSchema(many=True, collection=collection).dump(records)

    return json_response(200, records)


@api('/collections/<int:id>/groups')
@permission_required('read', 'collection', 'id')
@scopes_required('collection.read')
def get_collection_groups(id):
    collection = Collection.query.get_active_or_404(id)
    linkable_only = request.args.get('linkable', False, type=bool)

    groups = get_linked_objects(Group, collection.groups, linkable_only)
    groups = GroupSchema(many=True, collection=collection).dump(groups)

    return json_response(200, groups)


@api('/collections/<int:id>/roles/users')
@permission_required('read', 'collection', 'id')
@scopes_required('collection.read')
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
    user_roles = schema.dump_from_query(user_roles)
    return json_response(200, user_roles)


@api('/collections/<int:id>/roles/groups')
@permission_required('read', 'collection', 'id')
@scopes_required('collection.read')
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
    user_roles = schema.dump_from_query(group_roles)
    return json_response(200, user_roles)


@api('/collections/<int:id>/revisions')
@permission_required('read', 'collection', 'id')
@scopes_required('collection.read')
def get_collection_revisions(id):
    collection = Collection.query.get_active_or_404(id)

    page, per_page = paginated_request_data()

    revisions = collection.revisions \
        .join(Revision) \
        .distinct() \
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
        schema=CollectionSchema,
        api_endpoint='api.get_collection_revision',
        view_endpoint='collections.view_revision',
        endpoint_args={'collection_id': collection.id},
    )
    revisions = schema.dump(revisions.items)
    data['items'] = revisions

    return json_response(200, data)


@api('/collections/<int:collection_id>/revisions/<int:revision_id>')
@permission_required('read', 'collection', 'collection_id')
@scopes_required('collection.read')
def get_collection_revision(collection_id, revision_id):
    collection = Collection.query.get_active_or_404(collection_id)
    revision = Collection._revision_class.query.get_or_404(revision_id)

    if collection.id != revision.collection_id:
        abort(404)

    schema = ObjectRevisionSchema(
        schema=CollectionSchema,
        api_endpoint='api.get_collection_revision',
        view_endpoint='collections.view_revision',
        endpoint_args={'collection_id': collection.id},
    )
    revision = schema.dump(revision)

    return json_response(200, revision)


@api('/collections/select')
@login_required
@scopes_required()
def select_collections():
    return get_selected_objects(Collection)
