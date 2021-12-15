# Copyright 2021 Karlsruhe Institute of Technology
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
import os

from flask import current_app
from flask import send_file

import kadi.lib.constants as const
from kadi.lib.api.blueprint import bp
from kadi.lib.api.core import internal
from kadi.lib.api.core import json_error_response
from kadi.lib.config.core import get_sys_config
from kadi.lib.storage.misc import create_misc_storage


@bp.get("/config/index_image", v=None)
@internal
def preview_index_image():
    """Preview the configured index image directly in the browser."""
    image_identifier = get_sys_config("INDEX_IMAGE", use_fallback=False)
    file = None

    # Check whether an image that was uploaded via the GUI should be used or try to use
    # the path specified directly in the config file as fallback, if applicable.
    if image_identifier is not None:
        storage = create_misc_storage()
        filepath = storage.create_filepath(image_identifier)

        if storage.exists(filepath):
            file = storage.open(filepath)
    else:
        filepath = current_app.config["INDEX_IMAGE"]

        if filepath is not None and os.path.isfile(filepath):
            # pylint: disable=consider-using-with
            file = open(filepath, mode="rb")

    if file is not None:
        # Just cache the image for one day, no matter how it was configured.
        return send_file(
            file,
            mimetype="image/jpeg",
            download_name="index.jpg",
            etag=False,
            max_age=const.ONE_DAY,
        )

    return json_error_response(404)
