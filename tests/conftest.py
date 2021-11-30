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
from .fixtures.core import _app
from .fixtures.core import _app_context
from .fixtures.core import _db
from .fixtures.core import _elasticsearch
from .fixtures.core import _patch_config_storage_path
from .fixtures.core import api_client
from .fixtures.core import client
from .fixtures.core import db
from .fixtures.core import getfixture
from .fixtures.core import register_view
from .fixtures.core import request_context
from .fixtures.core import user_context
from .fixtures.core import user_session
from .fixtures.resources import dummy_access_token
from .fixtures.resources import dummy_collection
from .fixtures.resources import dummy_direct_storage
from .fixtures.resources import dummy_file
from .fixtures.resources import dummy_group
from .fixtures.resources import dummy_image
from .fixtures.resources import dummy_license
from .fixtures.resources import dummy_record
from .fixtures.resources import dummy_template
from .fixtures.resources import dummy_upload
from .fixtures.resources import dummy_user
from .fixtures.resources import new_access_token
from .fixtures.resources import new_collection
from .fixtures.resources import new_file
from .fixtures.resources import new_group
from .fixtures.resources import new_record
from .fixtures.resources import new_template
from .fixtures.resources import new_upload
from .fixtures.resources import new_user
from .fixtures.resources import patch_local_storage_path
