# Copyright 2022 Karlsruhe Institute of Technology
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
import json

import requests
from flask import Blueprint
from flask import current_app
from flask import make_response
from flask import render_template
from flask import request
from flask_login import login_required

from .core import PLUGIN_NAME
from .forms import InfluxDBPluginConfigForm
from kadi.lib.api.utils import status
from kadi.lib.web import qparam
from kadi.plugins import api_bp
from kadi.plugins import get_plugin_config
from kadi.plugins import get_user_config
from kadi.plugins import hookimpl
from kadi.plugins import json_error_response
from kadi.plugins import url_for

bp = Blueprint(
    PLUGIN_NAME,
    __name__,
    url_prefix="/influxdb",
    template_folder="templates",
    static_folder="static",
)


def _validate_plugin_config(name, plugin_config):
    if (
        not plugin_config
        or name not in plugin_config
        or not plugin_config[name].get("url")
    ):
        current_app.logger.error(f"Invalid plugin config for InfluxDB '{name}'")
        return False

    return True


def _validate_user_config(name, user_config):
    if name not in user_config or not user_config[name].get("token"):
        return json_error_response(
            401, f"No valid access token was supplied for '{name}'."
        )

    return None


@hookimpl
def kadi_register_capabilities():
    return "influxdb"


@hookimpl
def kadi_register_blueprints(app):
    app.register_blueprint(bp)


@hookimpl
def kadi_get_scripts():
    if request.endpoint != "settings.manage_preferences":
        return None

    return url_for("influxdb.static", filename="influxdb-field.js")


@hookimpl
def kadi_get_translations_bundles(locale):
    de = {
        "No token specified.": "Kein Token angegeben.",
        "Database disabled.": "Datenbank deaktiviert.",
    }

    translations = {"de": de}

    return translations.get(locale)


@api_bp.post("/influxdb/<string:name>/query")
@login_required
@qparam("orgID")
@status(200, "The query was successful. The body contains the result.")
def influxdb_query(name, qparams):
    """Query data from a configured InfluxDB.

    This endpoint is a proxy to the InfluxDB query endpoint. Further information about
    this endpoint can be found here:
    https://docs.influxdata.com/influxdb/v2.2/api/#operation/PostQuery

    :param name: The name of the key used to store the user config for the InfluxDB.
    """
    plugin_config = get_plugin_config(PLUGIN_NAME)

    if not _validate_plugin_config(name, plugin_config):
        return json_error_response(500)

    user_config = get_user_config(
        key=InfluxDBPluginConfigForm.influxdbs_config_key, default=[], decrypt=True
    )

    user_config = {config["name"]: config for config in user_config}

    response = _validate_user_config(name, user_config)
    if response is not None:
        return response

    # Required headers.
    headers = {
        "Authorization": f"Token {user_config[name].get('token')}",
        "Content-Type": request.content_type,
    }

    try:
        url = f"{plugin_config[name].get('url')}/api/v2/query?orgID={qparams['orgID']}"

        influxdb_response = requests.post(
            url=url,
            data=request.data,
            headers=headers,
            timeout=plugin_config[name].get("timeout", 10),
        )
    except (requests.ConnectionError, requests.Timeout):
        return json_error_response(
            404,
            description=f"Failed to establish a connection to InfluxDB '{name}'",
        )
    except Exception as e:
        current_app.logger.exception(e)
        return json_error_response(
            500, description=f"Request to InfluxDB '{name}' failed"
        )

    # Handle errors that are produced directly by the accessed InfluxDB.
    if influxdb_response.status_code != 200:
        return json_error_response(
            influxdb_response.status_code,
            description=json.loads(influxdb_response.text),
        )

    response = make_response(influxdb_response.content)
    response.headers["Content-Type"] = "text/csv"
    return response


@hookimpl
def kadi_get_preferences_config():

    # No InfluxDB's configured. Return None to avoid displaying the UI.
    plugin_config = get_plugin_config(PLUGIN_NAME)
    if not plugin_config:
        return None

    form = InfluxDBPluginConfigForm()

    influx_config = {}

    for name in plugin_config:
        influx_config[name] = {
            **plugin_config[name],
            "query_endpoint": url_for("api.influxdb_query", name=name),
        }

    return {
        "title": "InfluxDB",
        "form": form,
        "get_template": lambda: render_template(
            "influxdb/preferences_influxdb.html", form=form, plugin_config=influx_config
        ),
    }
