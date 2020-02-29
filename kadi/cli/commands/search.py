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


import click
from flask import current_app

from kadi.cli.main import kadi
from kadi.cli.utils import echo, ensure_not_prod, success, warning
from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.search.core import (
    add_to_index,
    create_index,
    SearchableMixin,
)
from kadi.lib.search.elasticsearch import es


@kadi.group()
def search():
    """Utility commands for managing the search index."""


def _create_indices():
    for tablename in db.metadata.tables.keys():
        model = get_class_by_tablename(tablename)
        if model is not None and issubclass(model, SearchableMixin):
            create_index(model)


@search.command()
def init():
    """Create all search indices."""
    _create_indices()
    success('Search indices created successfully.')


@search.command()
@click.option('--i-am-sure', is_flag=True)
@ensure_not_prod(True)
def reindex(i_am_sure):
    """Rebuild the search index."""
    if not i_am_sure:
        warning("This will rebuild all search indices of instance(s) '{}'. If"
                " you are sure you want to do this, use the flag --i-am-sure."
                .format(current_app.config['ELASTICSEARCH_HOSTS']))
        return

    _create_indices()

    for tablename in db.metadata.tables.keys():
        model = get_class_by_tablename(tablename)

        if model is None or not issubclass(model, SearchableMixin):
            continue

        alias = tablename

        old_index = list(es.indices.get_alias(alias).keys())[0]
        new_index = create_index(model, force=True)

        echo("Populating new index '{}' for alias '{}'..."
             .format(new_index, alias))

        for obj in model.query:
            add_to_index(obj, index=new_index)

        # Point the alias to the new index.
        es.indices.update_aliases({
            'actions': [
                {'remove': {'index': old_index, 'alias': alias}},
                {'add': {'index': new_index, 'alias': alias}},
            ]
        })

        es.indices.delete(old_index)
        success("Moved alias '{}' from old index '{}' to new index '{}'"
                .format(alias, old_index, new_index))
