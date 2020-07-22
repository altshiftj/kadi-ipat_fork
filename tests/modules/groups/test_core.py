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
from kadi.lib.resources.utils import add_link
from kadi.modules.groups.core import delete_group
from kadi.modules.groups.core import purge_group
from kadi.modules.groups.core import restore_group
from kadi.modules.groups.models import Group
from kadi.modules.permissions.utils import add_role


def test_purge_group(
    db, dummy_collection, dummy_group, dummy_record, new_user, user_context
):
    """Test if groups are purged correctly."""
    with user_context():
        permitted_user = new_user()

        add_link(dummy_group.records, dummy_record)
        add_link(dummy_group.collections, dummy_collection)
        add_role(permitted_user, "group", dummy_group.id, "member")
        db.session.commit()

        # Create some revisions.
        delete_group(dummy_group)
        db.session.commit()

        restore_group(dummy_group)
        db.session.commit()

        purge_group(dummy_group)
        db.session.commit()

        assert Group.query.get(dummy_group.id) is None
        assert dummy_record.groups.count() == 0
        assert dummy_collection.groups.count() == 0
        # Only the system role should remain.
        assert permitted_user.roles.count() == 1
