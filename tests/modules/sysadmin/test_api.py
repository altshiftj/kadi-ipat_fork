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

import kadi.lib.constants as const
from kadi.lib.web import url_for
from kadi.modules.sysadmin.utils import save_index_image
from tests.utils import check_api_response


def test_preview_index_image(monkeypatch, tmp_path, client, dummy_image, user_session):
    """Test the internal "api.preview_index_image" endpoint."""
    endpoint = url_for("api.preview_index_image")

    # Test with an image provided via an absolute file path.
    filepath = os.path.join(tmp_path, "index.jpg")
    monkeypatch.setitem(current_app.config, const.SYS_CONFIG_INDEX_IMAGE, filepath)

    with open(filepath, mode="wb") as f:
        f.write(dummy_image.getbuffer())

    with user_session():
        response = client.get(endpoint)
        check_api_response(response, content_type="image/jpeg")
        response.close()

    # Test with an image provided via global config item.
    save_index_image(dummy_image)

    with user_session():
        response = client.get(endpoint)
        check_api_response(response, content_type="image/jpeg")
        response.close()


def test_get_latest_version(client, user_session):
    """Test the internal "api.get_latest_version" endpoint."""
    with user_session():
        response = client.get(url_for("api.get_latest_version"))
        check_api_response(response)
