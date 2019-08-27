from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from .models import Collection
from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db.tags import Tag
from kadi.lib.db.utils import update_object
from kadi.lib.objects.utils import sort_objects
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    setup_default_object_permissions,
)

def create_collection(creator=None, identifier=None, title=None,
                      description='', tags=None, state='active',
                      visibility='private'):
    creator = creator if creator is not None else current_user

    collection = Collection.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=strip_markdown(description),
        state=state,
        visibility=visibility,
    )

    if tags is not None:
        Tag.tag_object(collection, tags)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return None

    setup_default_object_permissions(collection, creator, 'admin')

    return collection

def update_collection(collection, description=None, tags=None, **kwargs):
    update_object(collection, **kwargs)

    if description is not None:
        collection.description = description
        collection.plain_description = strip_markdown(description)

    if tags is not None:
        Tag.tag_object(collection, tags)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    return True

def search_collections(query=None, sort=None, tags=None, page=None,
                       per_page=None, collections_query=None):
    if not collections_query:
        collections_query = get_permitted_objects(
                current_user,
                'read',
                'collection',
            ).active()

    # Sort collections by criterion.
    collections_query = collections_query.order_by(Collection.created_at.desc())
    if not query or sort != 'relevance':
        collections_query = sort_objects(Collection, collections_query, sort)

    # Filter collections by tags.
    if tags:
        collections_query = collections_query \
            .join(Collection.tags) \
            .filter(Tag.name.in_(tags)) \
            .distinct()

    # Filter collections by query and paginate.
    per_page = per_page if per_page is not None else 10
    if query:
        ids = [obj.id for obj in collections_query]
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
