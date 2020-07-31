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
from io import BytesIO

import pytest
from PIL import Image


@pytest.fixture
def dummy_image():
    """Fixture to create an in-memory JPEG image with a single white pixel."""
    image = Image.new("RGB", size=(1, 1), color=(255, 255, 255))

    file = BytesIO()
    image.save(file, "JPEG")
    file.seek(0)

    return file
