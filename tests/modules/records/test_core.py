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
from kadi.modules.permissions.utils import add_role
from kadi.modules.records.core import delete_record
from kadi.modules.records.core import purge_record
from kadi.modules.records.core import restore_record
from kadi.modules.records.models import Record


def test_purge_record(
    db, dummy_collection, dummy_group, dummy_record, new_user, user_context
):
    """Test if records are purged correctly."""
    with user_context():
        permitted_user = new_user()

        add_link(dummy_record.collections, dummy_collection)
        add_link(dummy_record.groups, dummy_group)
        add_role(permitted_user, "record", dummy_record.id, "member")

        db.session.commit()

        # Create some revisions.
        delete_record(dummy_record)
        db.session.commit()

        restore_record(dummy_record)
        db.session.commit()

        purge_record(dummy_record)
        db.session.commit()

        assert Record.query.get(dummy_record.id) is None
        assert dummy_collection.records.count() == 0
        assert dummy_group.records.count() == 0
        # Only the system role should remain.
        assert permitted_user.roles.count() == 1
