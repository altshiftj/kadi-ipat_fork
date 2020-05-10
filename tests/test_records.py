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
# pylint: disable=missing-function-docstring
from kadi.lib.resources.utils import add_link
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.permissions.utils import add_role
from kadi.modules.records.core import delete_record
from kadi.modules.records.core import purge_record
from kadi.modules.records.core import restore_record
from kadi.modules.records.models import Record


def test_purge_record(db, new_resource, new_user, user_context):
    creator = new_user()
    test_user = new_user()
    user_context(creator)

    record = new_resource(Record, creator)
    collection = new_resource(Collection, creator)
    group = new_resource(Group, creator)

    add_link(record.collections, collection)
    add_link(record.groups, group)
    add_role(test_user, "record", record.id, "member")

    # TODO: Also add a file to the record, once file uploading has been tested
    # separately

    db.session.commit()

    # Create some revisions.
    delete_record(record)
    db.session.commit()

    restore_record(record)
    db.session.commit()

    purge_record(record)
    db.session.commit()

    assert Record.query.get(record.id) is None
    assert collection.records.count() == 0
    assert group.records.count() == 0
    # Only the system role should remain.
    assert test_user.roles.count() == 1
