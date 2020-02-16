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


from flask import abort, g, request
from flask_login import LoginManager

from kadi.ext.csrf import csrf
from kadi.lib.api.models import AccessToken
from kadi.modules.accounts.models import User
from kadi.modules.errors.utils import json_error_response


login = LoginManager()


@login.user_loader
def _load_user_from_session(user_id):
    # Also use CSRF protection when using the API through the session.
    if request.path.startswith('/api'):
        csrf.protect()

    user = User.query.get(int(user_id))
    return user


@login.request_loader
def _load_user_from_request(request):
    auth = request.headers.get('Authorization')
    if auth:
        parts = auth.split(None, 1)
        if len(parts) == 2 and parts[0] == 'Bearer':
            access_token = AccessToken.filter_by_token(parts[1])

            if access_token:
                # Restrict token access to API endpoints only.
                if not request.path.startswith('/api'):
                    abort(json_error_response(404))

                if access_token.is_expired:
                    abort(json_error_response(
                        401,
                        description='Access Token has expired.',
                    ))

                g.access_token = access_token
                return User.query.get(access_token.user_id)

    return None


@login.unauthorized_handler
def _unauthorized():
    abort(404)
