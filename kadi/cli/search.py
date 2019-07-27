import click
from flask.cli import with_appcontext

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
@with_appcontext
def reindex():
    """Rebuild the search index."""

    for index in es.indices.get('*'):
        es.indices.delete(index=index)

    _reindex(Record)
    _reindex(Collection)
    _reindex(Group)

    print('Rebuild complete')
