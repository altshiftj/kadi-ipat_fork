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

from kadi.lib.config.core import get_sys_config
from kadi.lib.config.models import ConfigItem
from kadi.lib.storage.misc import create_misc_storage
from kadi.modules.sysadmin.utils import delete_index_image
from kadi.modules.sysadmin.utils import save_index_image
from kadi.modules.sysadmin.utils import sysadmin_required
from tests.utils import check_view_response


def test_sysadmin_required(client, dummy_user, register_view, user_session):
    """Test if the "sysadmin_required" decorator works correctly."""
    endpoint = register_view(sysadmin_required(lambda: ""))

    with user_session():
        # Unpermitted request.
        response = client.get(endpoint)
        check_view_response(response, status_code=404)

        # Permitted request.
        dummy_user.is_sysadmin = True

        response = client.get(endpoint)
        check_view_response(response)


def test_save_index_image(dummy_image):
    """Test if saving the index image works correctly."""
    storage = create_misc_storage()

    save_index_image(dummy_image)
    image_identifier = get_sys_config("INDEX_IMAGE", use_fallback=False)

    assert image_identifier is not None
    assert os.listdir(storage.root_directory)[0] == image_identifier[:2]
    assert os.path.isfile(storage.create_filepath(image_identifier))


def test_delete_index_image(dummy_image):
    """Test if deleting the index image works correctly."""
    storage = create_misc_storage()

    save_index_image(dummy_image)
    image_identifier = get_sys_config("INDEX_IMAGE", use_fallback=False)

    delete_index_image(keep_config=True)

    assert ConfigItem.query.first().value == image_identifier
    assert not os.listdir(storage.root_directory)

    delete_index_image()

    assert not ConfigItem.query.all()
    assert not os.listdir(storage.root_directory)
