import click
from flask import current_app
from flask.cli import with_appcontext

from kadi.cli.utils import echo, ensure_not_prod, success, warning
from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.format import timestamp
from kadi.lib.search.core import add_to_index, create_index
from kadi.lib.search.elasticsearch import es
from kadi.lib.utils import rgetattr


@click.group()
def search():
    """Utility commands for managing the search index."""


@search.command()
@click.option('--i-am-sure', is_flag=True)
@with_appcontext
@ensure_not_prod(True)
def reindex(i_am_sure):
    """Rebuild the search index."""

    if not i_am_sure:
        warning("This will rebuild all search indices of instance(s) '{}'. If"
                " you are sure you want to do this, use the flag --i-am-sure."
                .format(current_app.config['ELASTICSEARCH_HOSTS']))
        return

    for tablename in db.metadata.tables.keys():
        model = get_class_by_tablename(tablename)
        if rgetattr(model, 'Meta.search_index') is None:
            continue

        alias = tablename
        # Create the original index in case it does not exist yet.
        create_index(alias)

        old_index = list(es.indices.get_alias(alias).keys())[0]
        new_index = '{}_{}'.format(alias, timestamp())
        create_index(new_index, use_alias=False)

        echo("Creating new index '{}' for alias '{}'..."
             .format(new_index, alias))
        for obj in model.query:
            add_to_index(new_index, obj)

        es.indices.update_aliases({
            'actions': [
                {'remove': {'index': old_index, 'alias': alias}},
                {'add': {'index': new_index, 'alias': alias}}
            ]
        })

        es.indices.delete(old_index)
        success("Reindexed data from index '{}' to '{}'"
                .format(old_index, new_index))
