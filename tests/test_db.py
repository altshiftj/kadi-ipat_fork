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


from kadi.modules.records.models import Record


def test_timestamp(db, new_resource, new_user):
    creator = new_user()
    record = new_resource(Record, creator)
    db.session.commit()

    # Check if the timestamp gets updated.
    prev_timestamp = record.last_modified
    record.state = 'deleted'
    db.session.commit()

    assert record.last_modified != prev_timestamp

    # Check if the timestamp stays unchanged.
    prev_timestamp = record.last_modified
    record.identifier = 'test'
    db.session.commit()

    assert record.last_modified == prev_timestamp

    # Check if the timestamp gets updated again.
    prev_timestamp = record.last_modified
    record.state = 'active'
    db.session.commit()

    assert record.last_modified != prev_timestamp
