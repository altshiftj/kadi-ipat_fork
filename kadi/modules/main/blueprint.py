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
from flask import Blueprint
from flask import current_app
from flask import request

import kadi.lib.constants as const
from kadi.lib.api.utils import is_api_request
from kadi.lib.web import get_locale


bp = Blueprint("main", __name__, template_folder="templates")


@bp.after_app_request
def _after_app_request(response):
    if not is_api_request() and request.endpoint != "static":
        domain = None
        if current_app.env == "production":
            domain = "." + current_app.config["SERVER_NAME"]

        response.set_cookie(
            "locale",
            value=get_locale(),
            max_age=365 * const.ONE_DAY,
            domain=domain,
            samesite="Lax",
            secure=current_app.config["LOCALE_COOKIE_SECURE"],
        )

    return response


from . import views  # pylint: disable=unused-import
