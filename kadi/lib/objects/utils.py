from flask_login import current_user

from kadi.ext.db import db
from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    has_permission,
)


def get_selected_objects(model, actions, term, page, per_page=10):
    objects = []
    for action in actions:
        objects_query = get_permitted_objects(
            current_user,
            action,
            model.__tablename__,
        ).active()

        if objects_query:
            objects.append(objects_query)

    objects = objects[0].intersect(*objects[1:]) \
        .filter(db.or_(
            model.title.ilike('%{}%'.format(term)),
            model.identifier.ilike('%{}%'.format(term)),
        )) \
        .order_by(model.title) \
        .paginate(page, per_page, False)

    return objects


def get_linked_objects(model, relationship, linkable_only=False):
    objects = get_permitted_objects(
        current_user,
        'read',
        model.__tablename__,
    ) \
    .active() \
    .with_entities(model.id)

    if linkable_only:
        objects = get_permitted_objects(
                current_user,
                'link',
                model.__tablename__,
            ) \
            .with_entities(model.id) \
            .intersect(objects)

    objects = relationship \
        .filter(model.id.in_(objects), model.state == 'active') \
        .order_by(model.title)

    return objects


def add_link(relationship, obj):
    if not has_permission(
                current_user,
                'link',
                obj.__tablename__,
                obj.id,
            ):
        raise KadiPermissionError('No permission to link object.')

    if obj not in relationship:
        relationship.append(obj)
        return True
    return False


def remove_link(relationship, obj):
    if not has_permission(
                current_user,
                'link',
                obj.__tablename__,
                obj.id,
            ):
        raise KadiPermissionError('No permission to unlink object.')

    if obj in relationship:
        relationship.remove(obj)
        return True
    return False


def search_objects(model, objects_query, query=None, page=None, per_page=None,
                   sort=None):
    # Filter and potentially sort by query.
    if query:
        objects_query, total = model.search(
            query,
            page=page,
            per_page=per_page,
            filter_ids=[obj.id for obj in objects_query],
            sort=(sort == 'relevance'),
        )

    # Sort if not done so already.
    if not (query and sort == 'relevance'):
        if sort == 'created_at_asc':
            objects_query = objects_query.order_by(model.created_at.asc())
        elif sort == 'created_at_desc':
            objects_query = objects_query.order_by(model.created_at.desc())
        elif sort == 'last_modified_asc':
            objects_query = objects_query.order_by(model.last_modified.asc())
        elif sort == 'last_modified_desc':
            objects_query = objects_query.order_by(model.last_modified.desc())
        elif sort == 'title_asc':
            objects_query = objects_query.order_by(model.title.asc())
        elif sort == 'title_desc':
            objects_query = objects_query.order_by(model.title.desc())
        elif sort == 'identifier_asc':
            objects_query = objects_query.order_by(model.identifier.asc())
        elif sort == 'identifier_desc':
            objects_query = objects_query.order_by(model.identifier.desc())
        else:
            objects_query = objects_query.order_by(model.last_modified.desc())

    # Paginate if necessary.
    if not query:
        paginated_objects = objects_query.paginate(page, per_page, False)
        objects = paginated_objects.items
        total = paginated_objects.total
    else:
        objects = objects_query.all()

    return objects, total
