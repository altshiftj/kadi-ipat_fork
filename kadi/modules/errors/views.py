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
from flask import current_app
from flask import render_template
from werkzeug.exceptions import HTTPException

from kadi.ext.talisman import talisman
from kadi.lib.api.utils import is_api_request
from kadi.lib.web import request_wants_type

from .blueprint import bp
from .utils import get_error_message
from .utils import json_error_response


@bp.app_errorhandler(HTTPException)
def _app_errorhandler(e):
    # If another pre-request handler aborts with an exception, the nonce will never get
    # created, so we call all Flask-Talisman handlers manually again just in case.
    talisman._make_nonce()
    talisman._force_https()

    if is_api_request() or request_wants_type("application/json"):
        response = json_error_response(
            e.code, message=get_error_message(e.code), description=e.description
        )

    else:
        template = render_template(
            "errors/error.html",
            title=e.code,
            status_code=e.code,
            message=get_error_message(e.code),
            description=e.description,
        )

        response = current_app.response_class(response=template, status=e.code)

    talisman._set_response_headers(response)
    return response
