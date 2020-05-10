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
from kadi.lib.resources.utils import remove_link
from kadi.modules.collections.models import Collection
from kadi.modules.records.models import Record


def test_timestamp(db, new_resource, new_user):
    creator = new_user()

    record = new_resource(Record, creator)
    collection = new_resource(Collection, creator)

    db.session.commit()

    # Check if the timestamp gets updated when setting the state to deleted.
    prev_timestamp = record.last_modified
    record.state = "deleted"
    db.session.commit()

    assert record.last_modified != prev_timestamp

    # Check if the timestamp stays unchanged when the state is deleted.
    prev_timestamp = record.last_modified
    record.identifier = "test"
    db.session.commit()

    assert record.last_modified == prev_timestamp

    # Check if the timestamp gets updated again when setting the state to
    # active.
    prev_timestamp = record.last_modified
    record.state = "active"
    db.session.commit()

    assert record.last_modified != prev_timestamp

    # Check if the timestamp gets updated when modifying a relationship.
    prev_timestamp = record.last_modified
    add_link(record.collections, collection, user=creator)
    db.session.commit()

    assert record.last_modified != prev_timestamp

    # Check if the timestamp stays unchanged when modifying a relationship with a
    # deleted resource.
    prev_timestamp = record.last_modified
    collection.state = "deleted"
    remove_link(record.collections, collection, user=creator)
    db.session.commit()

    assert record.last_modified == prev_timestamp
