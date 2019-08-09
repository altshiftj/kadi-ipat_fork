from flask_login import current_user

from .models import Collection
from kadi.ext.db import db
from kadi.lib.common.objects import filter_objects_by_group, sort_objects
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    setup_default_object_permissions,
)

def create_collection(creator=None, identifier=None, title=None,
                      description='', plain_description=None, state='active',
                      visibility='private'):
    creator = creator if creator is not None else current_user
    plain_description = (plain_description if plain_description is not None
                         else description)

    collection = Collection.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=plain_description,
        state=state,
        visibility=visibility,
    )
    db.session.flush()

    setup_default_object_permissions(collection, creator, 'admin')

    return collection

def search_collections(query=None, groups=None, sort=None, page=None,
                       per_page=None, collections_query=None,
                       groups_query=None):
    if not collections_query:
        collections_query = get_permitted_objects(
                current_user,
                'read',
                'collection',
            ).active()

    # Filter collections by group.
    if groups:
        collections_query = filter_objects_by_group(
            collections_query,
            Collection.groups,
            identifiers=groups,
            groups_query=groups_query,
        )

    # Sort collections by criterion.
    collections_query = collections_query \
        .order_by(Collection.created_at.desc())
    if not query or sort != 'relevance':
        collections_query = sort_objects(Collection, collections_query, sort)

    # Filter collections by query and paginate.
    per_page = (per_page if per_page is not None
                else current_app.config['RESULTS_PER_PAGE'])
    if query:
        ids = [obj.id for obj in
               collections_query.with_entities(Collection.id)]
        ids, total_collections = Collection.search(
            query,
            page=page,
            per_page=per_page,
            filter_ids=ids,
            ids_only=True,
        )
        collections = collections_query.filter(Collection.id.in_(ids)).all()
    else:
        paginated_collections = collections_query \
            .paginate(page, per_page, False)
        total_collections = paginated_collections.total
        collections = paginated_collections.items

    return collections, total_collections
