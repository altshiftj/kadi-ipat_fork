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
from kadi.lib.web import url_for


api = partial(api.route, methods=['GET'])


@api('')
@login_required
def get_endpoints():
    """Get the base API endpoint that might be relevant for a client."""
    endpoints = {
        'collections': url_for('api.get_collections'),
        'groups': url_for('api.get_groups'),
        'notifications': url_for('api.get_notifications'),
        'permissions': url_for('api.get_permissions'),
        'records': url_for('api.get_records'),
        'users': url_for('api.get_users'),
    }

    return json_response(200, endpoints)
