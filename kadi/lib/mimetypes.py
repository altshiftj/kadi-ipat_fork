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
import json
import os

import kadi.lib.constants as const


def get_custom_mimetype(mimetype, filename):
    """Get the custom mimetype of a file

    :param mimetype: The magic mimetype of the file. Determined using magic.from_file().
    :param filename: The name of the examined file.
    :return: The mimetype of the file which is either the magic mimetype or custom
        mimetype such as the workflow mimetype 'application/x-flow+json'
    """
    buffer_size = const.ONE_MB

    if mimetype == "application/json" and os.path.getsize(filename) < buffer_size:
        with open(filename) as json_file:
            data = json.load(json_file)
            if "nodes" in data and "connections" in data:
                mimetype = "application/x-flow+json"
    return mimetype
