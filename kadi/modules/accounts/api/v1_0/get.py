from functools import partial

from flask import abort, current_app, render_template, request
from flask_login import current_user, login_required

from kadi.api.blueprint import api
from kadi.api.utils import create_pagination_data, json_response
from kadi.ext.db import db
from kadi.lib.storage.images import create_local_filename, preview_image
from kadi.modules.accounts.models import User
from kadi.modules.accounts.schemas import IdentitySchema, UserSchema
from kadi.modules.accounts.users import get_active_users
from kadi.modules.collections.models import Collection
from kadi.modules.collections.schemas import CollectionSchema
from kadi.modules.groups.models import Group
from kadi.modules.groups.schemas import GroupSchema
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    get_user_roles,
    permission_required,
)
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema

api = partial(api.route, methods=['GET'])

@api('/users')
@permission_required('read', 'user', None)
def get_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    per_page = 10 if per_page < 0 else per_page

    users = get_active_users().paginate(page, per_page, False)
    data = create_pagination_data(
        users.total,
        page,
        per_page,
        'api.get_users',
    )

    users = UserSchema(many=True).dump(users.items).data
    data['items'] = users

    return json_response(200, data)

@api('/users/<int:id>')
@permission_required('read', 'user', 'id')
def get_user(id):
    user = User.query.get_or_404(id)
    user = UserSchema().dump(user).data
    return json_response(200, user)

@api('/users/<int:id>/identities')
@permission_required('read', 'user', 'id')
def get_user_identities(id):
    user = User.query.get_or_404(id)
    identities = IdentitySchema(many=True).dump(user.identities).data
    return json_response(200, identities)

@api('/users/<int:id>/groups')
@permission_required('read', 'user', 'id')
def get_user_groups(id):
    user = User.query.get_or_404(id)

    group_ids = get_permitted_objects(current_user, 'read', 'group') \
        .active() \
        .with_entities(Group.id)

    groups = Group.query.filter(Group.id.in_(group_ids)) \

    user_roles = get_user_roles('group', user_ids=[user.id])
    group_ids = [role.object_id for _, role in user_roles]

    groups = Group.query \
        .filter(Group.id.in_(group_ids)) \
        .order_by(Group.identifier)

    groups = GroupSchema(many=True).dump(groups).data
    return json_response(200, groups)

@api('/users/<int:id>/records')
@permission_required('read', 'user', 'id')
def get_user_records(id):
    user = User.query.get_or_404(id)

    record_ids = get_permitted_objects(current_user, 'read', 'record') \
        .active() \
        .with_entities(Record.id)
    records = user.records \
        .filter(Record.id.in_(record_ids)) \
        .order_by(Record.identifier)

    records = RecordSchema(many=True).dump(records).data
    return json_response(200, records)

@api('/users/<int:id>/collections')
@permission_required('read', 'user', 'id')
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
        .order_by(Collection.identifier)

    collections = CollectionSchema(many=True).dump(collections).data
    return json_response(200, collections)

@api('/users/<int:id>/image')
@permission_required('read', 'user', 'id')
def preview_user_image(id):
    user = User.query.get_or_404(id)

    if user.image_name:
        filename = create_local_filename(str(user.image_name))
        return preview_image(filename)
    abort(404)

@api('/users/select')
@login_required
def select_users():
    page = request.args.get('page', 1, type=int)
    term = request.args.get('term', '')

    user_ids_query = get_permitted_objects(current_user, 'read', 'user') \
        .with_entities(User.id)

    identity_queries = []
    providers = current_app.config['AUTH_PROVIDERS']

    for provider, config in providers.items():
        model = config['model_class']
        identity_query = model.query \
            .filter(db.and_(
                    User.new_user_id == None,
                    model.user_id.in_(user_ids_query),
                    model.identifier.like('%{}%'.format(term))
                )
            ) \
            .with_entities(
                model.title,
                model.identifier,
                model.user_id,
                db.literal(model.Meta.identity_type['name']).label('type'),
            )
        identity_queries.append(identity_query)

    identities = identity_queries[0] \
        .union(*identity_queries[1:]) \
        .paginate(page=page, per_page=10)

    results = {'results': []}
    for identity in identities.items:
        if identity.user_id != current_user.id:
            results['results'].append({
                'id': identity.user_id,
                'text': '@' + identity.identifier,
                'body': render_template(
                    'accounts/snippets/select_user.html',
                    title=identity.title,
                    identifier=identity.identifier,
                    type=identity.type,
                )
            })

    results['pagination'] = {
        'more': identities.has_next
    }

    return json_response(200, results)
