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


# pylint: disable=unused-import


from .fixtures.core import _app  # noqa
from .fixtures.core import _app_context  # noqa
from .fixtures.core import _db  # noqa
from .fixtures.core import _elasticsearch  # noqa
from .fixtures.core import _patch_config_storage_paths  # noqa
from .fixtures.core import api_client  # noqa
from .fixtures.core import clear_user  # noqa
from .fixtures.core import client  # noqa
from .fixtures.core import db  # noqa
from .fixtures.core import get_fixture  # noqa
from .fixtures.core import request_context  # noqa
from .fixtures.core import user_session  # noqa
from .fixtures.resources import dummy_collection  # noqa
from .fixtures.resources import dummy_file  # noqa
from .fixtures.resources import dummy_group  # noqa
from .fixtures.resources import dummy_image  # noqa
from .fixtures.resources import dummy_license  # noqa
from .fixtures.resources import dummy_oauth2_server_client  # noqa
from .fixtures.resources import dummy_personal_token  # noqa
from .fixtures.resources import dummy_record  # noqa
from .fixtures.resources import dummy_template  # noqa
from .fixtures.resources import dummy_upload  # noqa
from .fixtures.resources import dummy_user  # noqa
from .fixtures.resources import new_collection  # noqa
from .fixtures.resources import new_file  # noqa
from .fixtures.resources import new_group  # noqa
from .fixtures.resources import new_oauth2_server_client  # noqa
from .fixtures.resources import new_oauth2_server_token  # noqa
from .fixtures.resources import new_personal_token  # noqa
from .fixtures.resources import new_record  # noqa
from .fixtures.resources import new_template  # noqa
from .fixtures.resources import new_upload  # noqa
from .fixtures.resources import new_user  # noqa
