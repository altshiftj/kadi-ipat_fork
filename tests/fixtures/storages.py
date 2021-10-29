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

from kadi.lib.storage.local import LocalStorage


@pytest.fixture
def dummy_storage():
    """Fixture to create a dummy storage."""

    class TestStorage(LocalStorage):
        """Wraps the local storage for direct upload instead of chunked."""

        def __init__(self, max_size=None):
            super().__init__(max_size=max_size)
            self._storage_type = "test-local"
            self._upload_type = "direct"

    return TestStorage()
