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


# pylint: disable=missing-function-docstring

from functools import partial

from flask import abort, request
from flask_login import current_user, login_required
from marshmallow.fields import DateTime

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.models import AccessToken
from kadi.lib.api.schemas import AccessTokenSchema
from kadi.lib.api.utils import (
    create_pagination_data,
    get_scopes,
    json_response,
    scopes_required,
)
from kadi.lib.flask import paginated_request_data, url_for
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.records.models import Record
from kadi.modules.settings.models import MetadataTemplate
from kadi.modules.settings.schemas import MetadataTemplateSchema


api = partial(api.route, methods=['GET'])


@api('/settings/metadata_templates')
@login_required
@scopes_required()
def get_metadata_templates():
    page, per_page = paginated_request_data()

    templates = current_user.metadata_templates \
        .order_by(MetadataTemplate.created_at.desc()) \
        .paginate(page, per_page, False)

    data = create_pagination_data(
        templates.total,
        page,
        per_page,
        'api.get_metadata_templates',
    )

    schema = MetadataTemplateSchema(many=True)
    templates = schema.dump(templates.items)

    data['items'] = templates
    data['_actions'] = {'new_template': url_for('api.new_metadata_template')}

    return json_response(200, data)


@api('/settings/metadata_templates/<int:id>')
@login_required
@scopes_required()
def get_metadata_template(id):
    template = MetadataTemplate.query.get_or_404(id)
    if template.creator != current_user:
        abort(404)

    schema = MetadataTemplateSchema()
    template = schema.dump(template)

    return json_response(200, template)


@api('/settings/metadata_templates/select')
@login_required
@scopes_required()
def select_metadata_templates():
    page = request.args.get('page', 1, type=int)
    term = request.args.get('term', '')

    templates = current_user.metadata_templates \
        .filter(MetadataTemplate.name.ilike('%{}%'.format(term))) \
        .order_by(MetadataTemplate.name) \
        .paginate(page, 10, False)

    results = {'results': []}
    for template in templates.items:
        results['results'].append({
            'id': template.id,
            'text': template.name,
            'endpoint': url_for('api.get_metadata_template', id=template.id),
        })

    results['pagination'] = {
        'more': templates.has_next,
    }

    return json_response(200, results)


@api('/settings/access_tokens')
@login_required
@scopes_required()
def get_access_tokens():
    page, per_page = paginated_request_data()

    tokens = current_user.access_tokens \
        .order_by(AccessToken.created_at.desc()) \
        .paginate(page, per_page, False)

    data = create_pagination_data(
        tokens.total,
        page,
        per_page,
        'api.get_access_tokens',
    )

    schema = AccessTokenSchema(many=True)
    tokens = schema.dump(tokens.items)
    data['items'] = tokens

    return json_response(200, data)


@api('/settings/access_token_scopes')
@login_required
@scopes_required()
def get_access_token_scopes():
    scopes = get_scopes()
    return json_response(200, scopes)


@api('/settings/deleted_objects')
@login_required
@scopes_required()
def get_deleted_objects():
    page, per_page = paginated_request_data()

    object_queries = []
    for model in [Record, Collection, Group]:
        objects_query = model.query \
            .filter(
                model.user_id == current_user.id,
                model.state == 'deleted',
            ) \
            .with_entities(
                model.id,
                model.title,
                model.identifier,
                model.last_modified.label('deleted_at'),
                db.literal(model.__tablename__).label('type'),
            )
        object_queries.append(objects_query)

    objects = object_queries[0] \
        .union(*object_queries[1:]) \
        .order_by(db.desc('deleted_at')) \
        .paginate(page, per_page, False)

    data = create_pagination_data(
        objects.total,
        page,
        per_page,
        'api.get_deleted_objects',
    )

    date_field = DateTime()
    for obj in objects.items:
        # Probably not worth it to create a separate schema for this.
        item = {
            'id': obj.id,
            'title': obj.title,
            'identifier': obj.identifier,
            'type': obj.type,
            'deleted_at': date_field.serialize('deleted_at', obj),
            '_links': {'restore': url_for(
                'api.restore_' + obj.type,
                id=obj.id,
            )},
        }

        data['items'].append(item)

    return json_response(200, data)
