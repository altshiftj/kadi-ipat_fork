from flask_login import current_user

from kadi.ext.db import db
from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.groups.models import Group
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
        .paginate(page=page, per_page=per_page)

    return objects

def get_linked_objects(model, relationship, linkable_only=False):
    objects = get_permitted_objects(current_user, 'read', model.__tablename__) \
        .active() \
        .with_entities(model.id)

    if linkable_only:
        objects = get_permitted_objects(
                current_user, 'link', model.__tablename__) \
            .with_entities(model.id) \
            .intersect(objects)

    objects = relationship \
        .filter(model.id.in_(objects), model.state == 'active') \
        .order_by(model.title)

    return objects

def add_object_link(relationship, object):
    if not has_permission(
            current_user, 'link', object.__tablename__, object.id):
        raise KadiPermissionError('No permission to link object')

    if object not in relationship:
        relationship.append(object)
        return True
    return False

def remove_object_link(relationship, object):
    if not has_permission(
            current_user, 'link', object.__tablename__, object.id):
        raise KadiPermissionError('No permission to unlink object')

    if object in relationship:
        relationship.remove(object)
        return True
    return False

def filter_objects_by_group(query, relationship, ids=[], identifiers=[],
                            groups_query=None):
    if not groups_query:
        groups_query = get_permitted_objects(current_user, 'read', 'group') \
            .active()

    group_ids = groups_query \
        .filter(db.or_(Group.id.in_(ids), Group.identifier.in_(identifiers))) \
        .with_entities(Group.id)

    return query.join(relationship).filter(Group.id.in_(group_ids))

def sort_objects(object, query, criterion):
    query = query.order_by(None)
    if criterion == 'created_at':
        return query.order_by(object.created_at.desc())
    elif criterion == 'last_modified':
        return query.order_by(object.last_modified.desc())
    elif criterion == 'title_asc':
        return query.order_by(object.title.asc())
    elif criterion == 'title_desc':
        return query.order_by(object.title.desc())
    elif criterion == 'identifier_asc':
        return query.order_by(object.identifier.asc())
    elif criterion == 'identifier_desc':
        return query.order_by(object.identifier.desc())
    return query.order_by(object.created_at.desc())
