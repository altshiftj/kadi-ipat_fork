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


from elasticsearch_dsl import Date, Document, InnerDoc, Keyword, Object, Text

from kadi.lib.search.core import MappingMixin
from kadi.lib.search.elasticsearch import es

from .models import Record


class ExtrasMapping(InnerDoc):
    """Search mapping for extra record metadata.

    See :attr:`.Record.extras`.
    """

    key = Text(required=True)

    type = Text(required=True)

    unit = Text()

    value = Text() # Has to be always text for now, as the types can differ.


class RecordMapping(Document, MappingMixin):
    """Search mapping for records.

    See :class:`.Record`.
    """

    class Index:
        """Container for index metadata."""

        aliases = {
            Record.__tablename__: {},
        }

        using = es

    identifier = Text(required=True, fields={'keyword': Keyword()})

    title = Text(required=True, fields={'keyword': Keyword()})

    plain_description = Text(required=True)

    extras = Object(ExtrasMapping)

    created_at = Date(required=True, default_timezone='UTC')

    last_modified = Date(required=True, default_timezone='UTC')
