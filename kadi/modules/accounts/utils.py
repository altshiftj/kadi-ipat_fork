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

from jinja2 import Markup

from .schemas import UserSchema


def json_user(user):
    """Convert a user into JSON.

    Especially useful to easily pass the attributes of a user directly into a
    dynamically client-side rendered component.

    :param user: The user.
    :return: The converted user as HTML-escaped JSON string.
    """

    # Exclude the about information, as it will most likely never be needed for
    # this kind of usage.
    schema = UserSchema(_internal=True, exclude=['about'])
    user = schema.dump(user)

    return Markup.escape(json.dumps(user))
