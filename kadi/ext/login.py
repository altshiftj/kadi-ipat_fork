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
from flask import abort
from flask import current_app
from flask import flash
from flask import g
from flask import redirect
from flask import request
from flask_login import LoginManager
from flask_login import make_next_param

from kadi.ext.csrf import csrf
from kadi.lib.api.utils import get_api_access_token
from kadi.lib.api.utils import is_api_request
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.errors.utils import json_error_response


login = LoginManager()


@login.user_loader
def _load_user_from_session(user_id):
    # Also use CSRF protection (if enabled) when using the API through the session.
    if is_api_request() and current_app.config["WTF_CSRF_ENABLED"]:
        csrf.protect()

    user = User.query.get(int(user_id))
    return user


@login.request_loader
def _load_user_from_request(request):
    access_token = get_api_access_token()

    if access_token is not None:
        # Restrict token access to API endpoints only.
        if not is_api_request():
            abort(json_error_response(404))

        if access_token.is_expired:
            abort(json_error_response(401, description="Access Token has expired."))

        # Store the access token for the current request so it does not need to be
        # queried again.
        g.access_token = access_token
        return access_token.user

    return None


@login.unauthorized_handler
def _unauthorized():
    if is_api_request():
        abort(json_error_response(404))

    flash("You have to be logged in to access this page.", "info")

    next_url = make_next_param(url_for("accounts.login"), request.url)
    return redirect(url_for("accounts.login", next=next_url))
