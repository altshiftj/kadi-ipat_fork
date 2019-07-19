from uuid import uuid4

from flask import current_app, send_file
from flask_login import current_user

from .models import Group
from kadi.ext.db import db
from kadi.lib.images import (
    create_local_filename,
    delete_thumbnail,
    save_thumbnail,
)
from kadi.lib.common.objects import sort_objects
from kadi.lib.exceptions import KadiFilesizeExceededError
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    setup_default_object_permissions,
)

def create_group(creator=None, identifier=None, title=None, description='',
                 state='active', visibility='private'):
    creator = creator if creator is not None else current_user
    group = Group(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        state=state,
        visibility=visibility,
    )
    db.session.add(group)
    db.session.flush()

    setup_default_object_permissions(group, creator, 'admin')

    return group

def search_groups(query=None, sort=None, page=None, per_page=None,
                  groups_query=None):
    if not groups_query:
        groups_query = get_permitted_objects(current_user, 'read', 'group') \
            .active()

    # Sort groups by criterion.
    groups_query = groups_query.order_by(Group.created_at.desc())
    if not query or sort != 'relevance':
        groups_query = sort_objects(Group, groups_query, sort)

    # Filter groups by query and paginate.
    per_page = per_page if per_page is not None \
        else current_app.config['RESULTS_PER_PAGE']
    if query:
        ids = [obj.id for obj in groups_query.with_entities(Group.id)]
        ids, total_groups = Group.search(
            query,
            page=page,
            per_page=per_page,
            filter_ids=ids,
            ids_only=True,
        )
        groups = groups_query.filter(Group.id.in_(ids)).all()
    else:
        paginated_groups = groups_query.paginate(page, per_page, False)
        total_groups = paginated_groups.total
        groups = paginated_groups.items

    return groups, total_groups

def save_image(group, file_object):
    group.image_name = uuid4()
    db.session.add(group)
    db.session.commit()

    try:
        if not save_thumbnail(str(group.image_name), file_object):
            delete_image(group)
    except (ValueError, KadiFilesizeExceededError):
        delete_image(group)

def delete_image(group):
    delete_thumbnail(str(group.image_name))

    group.image_name = None
    db.session.add(group)
    db.session.commit()

def preview_image(group):
    filename = create_local_filename(str(group.image_name))
    return send_file(filename, mimetype='image/jpeg')
