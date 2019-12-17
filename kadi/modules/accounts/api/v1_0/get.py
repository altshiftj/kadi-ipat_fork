from functools import partial

from flask import abort, current_app, render_template, request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import (
    create_pagination_data,
    json_response,
    scopes_required,
)
from kadi.lib.flask import paginated_request_data
from kadi.lib.storage.images import preview_thumbnail
from kadi.modules.accounts.models import User
from kadi.modules.accounts.schemas import IdentitySchema, UserSchema
from kadi.modules.accounts.users import get_active_users, get_permitted_users
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.core import get_user_groups as _get_user_groups
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.core import (
    get_permitted_objects,
    permission_required,
)
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema


api = partial(api.route, methods=['GET'])


@api('/users')
@login_required
@scopes_required('user.read')
def get_users():
    page, per_page = paginated_request_data()

    users = get_active_users() \
        .order_by(User.id) \
        .paginate(page, per_page, False)

    data = create_pagination_data(
        users.total,
        page,
        per_page,
        'api.get_users',
    )

    users = UserSchema(many=True).dump(users.items)
    data['items'] = users

    return json_response(200, data)


@api('/users/<int:id>')
@permission_required('read', 'user', 'id')
@scopes_required('user.read')
def get_user(id):
    user = User.query.get_or_404(id)
    user = UserSchema().dump(user)
    return json_response(200, user)


@api('/users/<int:id>/identities')
@permission_required('read', 'user', 'id')
@scopes_required('user.read')
def get_user_identities(id):
    user = User.query.get_or_404(id)
    identities = IdentitySchema(many=True).dump(user.identities)
    return json_response(200, identities)


@api('/users/<int:id>/groups')
@permission_required('read', 'user', 'id')
@scopes_required('user.read')
def get_user_groups(id):
    user = User.query.get_or_404(id)

    group_ids = get_permitted_objects(current_user, 'read', 'group') \
        .with_entities(Group.id)

    groups = _get_user_groups(user) \
        .filter(Group.id.in_(group_ids)) \
        .order_by(Group.identifier)

    groups = GroupSchema(many=True).dump(groups)
    return json_response(200, groups)


@api('/users/<int:id>/records')
@permission_required('read', 'user', 'id')
@scopes_required('user.read')
def get_user_records(id):
    user = User.query.get_or_404(id)

    record_ids = get_permitted_objects(current_user, 'read', 'record') \
        .active() \
        .with_entities(Record.id)

    records = user.records \
        .filter(Record.id.in_(record_ids)) \
        .order_by(Record.last_modified.desc())

    records = RecordSchema(many=True).dump(records)
    return json_response(200, records)


@api('/users/<int:id>/collections')
@permission_required('read', 'user', 'id')
@scopes_required('user.read')
def get_user_collections(id):
    user = User.query.get_or_404(id)

    collection_ids = get_permitted_objects(
            current_user,
            'read',
            'collection',
        ) \
        .active() \
        .with_entities(Collection.id)

    collections = user.collections \
        .filter(Collection.id.in_(collection_ids)) \
        .order_by(Collection.last_modified.desc())

    collections = CollectionSchema(many=True).dump(collections)
    return json_response(200, collections)


@api('/users/<int:id>/image')
@permission_required('read', 'user', 'id')
@scopes_required('user.read')
def preview_user_image(id):
    user = User.query.get_or_404(id)

    if user.image_name:
        return preview_thumbnail(str(user.image_name))
    abort(404)


@api('/users/select')
@login_required
@scopes_required()
def select_users():
    page = request.args.get('page', 1, type=int)
    term = request.args.get('term', '')

    user_ids = get_permitted_users().with_entities(User.id)

    identity_queries = []
    for provider_config in current_app.config['AUTH_PROVIDERS'].values():
        model = provider_config['identity_class']
        identity_query = model.query \
            .filter(
                model.user_id.in_(user_ids),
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
        identity_queries.append(identity_query)

    identities = identity_queries[0] \
        .union(*identity_queries[1:]) \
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
