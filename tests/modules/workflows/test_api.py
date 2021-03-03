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
import pytest

from kadi.lib.web import url_for
from tests.utils import check_api_response


@pytest.mark.parametrize("endpoint", ["get_workflows", "get_tools"])
def test_get_workflows(endpoint, api_client, dummy_access_token):
    """Test the "api.get_workflows" and "api.get_tools" endpoints."""
    response = api_client(dummy_access_token).get(url_for(f"api.{endpoint}"))
    check_api_response(response)
