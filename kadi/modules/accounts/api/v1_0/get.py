# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from functools import partial

from flask import abort, current_app, render_template, request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import scopes_required
from kadi.lib.api.utils import create_pagination_data, json_response
from kadi.lib.flask import paginated_request_data
from kadi.lib.storage.local import preview_thumbnail
from kadi.modules.accounts.models import Identity, User
from kadi.modules.accounts.schemas import IdentitySchema, UserSchema
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.groups.utils import get_user_groups as _get_user_groups
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=['GET'])


@api('/users')
@login_required
@scopes_required('user.read')
def get_users():
    """Get all users.

    This endpoint supports pagination.

    :status 200: Return the users, ordered by their ID.
    """
    page, per_page = paginated_request_data()

    # Get only users that were not merged.
    users = User.query.filter(User.new_user_id == None) \
        .order_by(User.id) \
        .paginate(page, per_page, False)

    data = create_pagination_data(
        users.total,
        page,
        per_page,
        'api.get_users',
    )

    schema = UserSchema(many=True)
    users = schema.dump(users.items)
    data['items'] = users

    return json_response(200, data)


@api('/users/<int:id>')
@login_required
@scopes_required('user.read')
def get_user(id):
    """Get the user with the given ID.

    :status 200: Return the user.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    schema = UserSchema()
    user = schema.dump(user)

    return json_response(200, user)


@api('/users/<int:id>/identities')
@login_required
@scopes_required('user.read')
def get_user_identities(id):
    """Get all identities of the user with the given ID.

    :status 200: Return the identities, ordered by type.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    identities = user.identities.order_by(Identity.type)

    schema = IdentitySchema(many=True)
    identities = schema.dump(identities)

    return json_response(200, identities)


@api('/users/<int:id>/groups')
@login_required
@scopes_required('user.read', 'group.read')
def get_user_groups(id):
    """Get all groups the user with the given ID is a member of.

    :status 200: Return the groups, ordered by identifier.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    group_ids = get_permitted_objects(current_user, 'read', 'group') \
        .with_entities(Group.id)

    # Already filtered for active groups.
    groups = _get_user_groups(user) \
        .filter(Group.id.in_(group_ids)) \
        .order_by(Group.identifier)

    schema = GroupSchema(many=True)
    groups = schema.dump(groups)

    return json_response(200, groups)


@api('/users/<int:id>/records')
@login_required
@scopes_required('user.read', 'record.read')
def get_user_records(id):
    """Get all created records of the user with the given ID.

    :status 200: Return the records, ordered by identifier.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    record_ids = get_permitted_objects(current_user, 'read', 'record') \
        .active() \
        .with_entities(Record.id)

    records = user.records \
        .filter(Record.id.in_(record_ids)) \
        .order_by(Record.identifier)

    schema = RecordSchema(many=True)
    records = schema.dump(records)

    return json_response(200, records)


@api('/users/<int:id>/collections')
@login_required
@scopes_required('user.read', 'collection.read')
def get_user_collections(id):
    """Get all created collections of the user with the given ID.

    :status 200: Return the collections, ordered by identifier.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    collection_ids = get_permitted_objects(
            current_user,
            'read',
            'collection',
        ) \
        .active() \
        .with_entities(Collection.id)

    collections = user.collections \
        .filter(Collection.id.in_(collection_ids)) \
        .order_by(Collection.identifier)

    schema = CollectionSchema(many=True)
    collections = schema.dump(collections)

    return json_response(200, collections)


@api('/users/<int:id>/image')
@login_required
@scopes_required('user.read')
def preview_user_image(id):
    """Get the profile image of the user with the given ID.

    :status 200: Return the image.
    """
    user = User.query.get_or_404(id)
    if user.is_merged:
        abort(404)

    if user.image_name:
        return preview_thumbnail(str(user.image_name))

    abort(404)


@api('/users/select')
@login_required
@scopes_required()
def select_users():
    """Search users in a dynamic selections.

    Similar to :func:`kadi.lib.resources.api.get_selected_resources` but
    specifically for users having different identities. Does not support the
    **action[]** query parameter.
    """
    page = request.args.get('page', 1, type=int)
    term = request.args.get('term', '')

    queries = []
    for provider_config in current_app.config['AUTH_PROVIDERS'].values():
        model = provider_config['identity_class']
        identities_query = model.query \
            .filter(
                db.or_(
                    model.displayname.ilike('%{}%'.format(term)),
                    model.username.ilike('%{}%'.format(term)),
                ),
            ) \
            .with_entities(
                model.displayname.label('displayname'),
                model.username,
                model.user_id,
                db.literal(model.Meta.identity_type['name']).label('type'),
            )
        queries.append(identities_query)

    identities = queries[0] \
        .union(*queries[1:]) \
        .order_by('displayname') \
        .paginate(page, 10, False)

    data = {'results': []}
    for identity in identities.items:
        data['results'].append({
            'id': identity.user_id,
            'text': '@' + identity.username,
            'body': render_template(
                'accounts/snippets/select_user.html',
                displayname=identity.displayname,
                username=identity.username,
                type=identity.type,
            )
        })

    data['pagination'] = {
        'more': identities.has_next,
    }

    return json_response(200, data)
