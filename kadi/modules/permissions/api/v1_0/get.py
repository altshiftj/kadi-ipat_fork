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

from flask_login import login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response
from kadi.lib.flask import url_for


api = partial(api.route, methods=['GET'])


@api('/permissions')
@login_required
def get_permissions():
    """Get all permission endpoints.

    :status 200: Return the endpoints.
    """
    endpoints = {
        'roles': url_for('api.get_roles'),
    }

    return json_response(200, endpoints)


@api('/permissions/roles')
@login_required
def get_roles():
    """Get all role endpoints.

    :status 200: Return the endpoints.
    """
    endpoints = {
        'records': url_for('api.get_record_roles'),
        'collections': url_for('api.get_collection_roles'),
        'groups': url_for('api.get_group_roles'),
    }

    return json_response(200, endpoints)
