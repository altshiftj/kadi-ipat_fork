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


from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.models import Permission


def test_permissions(app, db, new_user):
    user = new_user()
    p = Permission.create(action='read', object='record', object_id=None)

    user.permissions.append(p)
    db.session.commit()

    assert has_permission(user, 'read', 'record', 1)
    assert has_permission(user, 'read', 'record', 2)
