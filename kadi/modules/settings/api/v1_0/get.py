from functools import partial

from flask_login import current_user, login_required

from kadi.api.blueprint import api
from kadi.api.models import AccessToken
from kadi.api.schemas import AccessTokenSchema
from kadi.api.utils import json_response
from kadi.modules.settings.models import MetadataTemplate
from kadi.modules.settings.schemas import MetadataTemplateSchema

api = partial(api.route, methods=['GET'])

@api('/settings/metadata_templates')
@login_required
def get_metadata_templates():
    templates = MetadataTemplate.query \
        .filter_by(creator=current_user) \
        .order_by(MetadataTemplate.created_at)

    templates = MetadataTemplateSchema(many=True).dump(templates).data
    return json_response(200, templates)

@api('/settings/metadata_templates/<int:id>')
@login_required
def get_metadata_template(id):
    template = MetadataTemplate.query \
        .filter_by(id=id, creator=current_user) \
        .first_or_404()

    template = MetadataTemplateSchema().dump(template).data
    return json_response(200, template)

@api('/settings/access_tokens')
@login_required
def get_access_tokens():
    tokens = AccessToken.query \
        .filter_by(user=current_user) \
        .order_by(AccessToken.created_at)

    tokens = AccessTokenSchema(many=True).dump(tokens).data
    return json_response(200, tokens)
