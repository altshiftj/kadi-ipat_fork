from flask_login import current_user

from kadi.ext.db import db
from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.permissions.core import (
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

def search_objects(model, query='', page=1, per_page=10, sort='_score',
                   filter_ids=None):
    start = (page - 1) * per_page
    end = start + per_page
    filter_ids = filter_ids if filter_ids is not None else []

    if sort not in ['_score', 'last_modified', '-last_modified', 'created_at',
                    '-created_at', 'title', '-title', 'identifier',
                    '-identifier']:
        sort = '_score'

    # We need to use the keyword field to sort by text property.
    if sort in ['title', '-title', 'identifier', '-identifier']:
        sort += '.keyword'

    if sort == '_score' and not query:
        sort = '-last_modified'

    return model.search(
        query,
        start=start,
        end=end,
        sort=sort,
        filter_ids=filter_ids,
    )
