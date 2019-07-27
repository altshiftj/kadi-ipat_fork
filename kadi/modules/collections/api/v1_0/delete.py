from functools import partial

from kadi.api.blueprint import api
from kadi.lib.common.api import remove_object_link, remove_role
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.permissions.permissions import permission_required
from kadi.modules.records.models import Record

api = partial(api.route, methods=['DELETE'])

@api('/collections/<int:collection_id>/records/<int:record_id>')
@permission_required('link', 'collection', 'collection_id')
def remove_collection_record(collection_id, record_id):
    collection = Collection.query.get_active_or_404(collection_id)
    record = Record.query.get_active_or_404(record_id)

    return remove_object_link(collection.records, record)

@api('/collections/<int:collection_id>/groups/<int:group_id>')
@permission_required('link', 'collection', 'collection_id')
def remove_collection_group(collection_id, group_id):
    collection = Collection.query.get_active_or_404(collection_id)
    group = Group.query.get_active_or_404(group_id)

    return remove_object_link(collection.groups, group)

@api('/collections/<int:collection_id>/roles/users/<int:user_id>')
@permission_required('permissions', 'collection', 'collection_id')
def remove_collection_user_role(collection_id, user_id):
    collection = Collection.query.get_active_or_404(collection_id)
    user = User.query.get_or_404(user_id)

    return remove_role(user, collection)

@api('/collections/<int:collection_id>/roles/groups/<int:group_id>')
@permission_required('permissions', 'collection', 'collection_id')
def remove_collection_group_role(collection_id, group_id):
    collection = Collection.query.get_active_or_404(collection_id)
    group = Group.query.get_active_or_404(group_id)

    return remove_role(group, collection)
