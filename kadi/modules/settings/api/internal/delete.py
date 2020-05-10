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

from flask import abort
from flask_login import current_user
from flask_login import login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.models import AccessToken
from kadi.lib.api.utils import json_response
from kadi.modules.settings.models import MetadataTemplate


api = partial(api.route, methods=["DELETE"])


@api("/settings/metadata_templates/<int:id>", v=None)
@login_required
@internal_endpoint
def remove_metadata_template(id):
    template = MetadataTemplate.query.get_or_404(id)
    if template.creator != current_user:
        abort(404)

    db.session.delete(template)
    db.session.commit()

    return json_response(204)


@api("/settings/access_tokens/<int:id>", v=None)
@login_required
@internal_endpoint
def remove_access_token(id):
    token = AccessToken.query.get_or_404(id)
    if token.user != current_user:
        abort(404)

    db.session.delete(token)
    db.session.commit()

    return json_response(204)
