import click
from flask import current_app
from flask.cli import with_appcontext

from kadi.cli.utils import ensure_not_prod, success, warning
from kadi.lib.search.elasticsearch import es
from kadi.lib.search.search import add_to_index
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.records.models import Record

@click.group()
def search():
    """Utility commands for managing the search index."""

def _reindex(model):
    for obj in model.query.all():
        add_to_index(model.__tablename__, obj)

@search.command()
@click.option('--i-am-sure', is_flag=True)
@click.option('--force', is_flag=True)
@with_appcontext
@ensure_not_prod
def reindex(i_am_sure, force):
    """Rebuild the search index."""

    if not i_am_sure:
        warning("This will rebuild all indices of instance(s) '{}'. If you are"
                " sure you want to do this, use the flag --i-am-sure."
                .format(current_app.config['ELASTICSEARCH_HOSTS']))
        return

    for index in es.indices.get('*'):
        es.indices.delete(index=index)

    _reindex(Record)
    _reindex(Collection)
    _reindex(Group)

    success('Rebuild complete')
