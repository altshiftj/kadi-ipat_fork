from uuid import uuid4

from flask import current_app
from flask_login import current_user

from .models import Group
from kadi.ext.db import db
from kadi.lib.common.objects import sort_objects
from kadi.lib.storage.images import (
    create_local_filename,
    delete_thumbnail,
    save_thumbnail,
)
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    setup_default_object_permissions,
)

def create_group(creator=None, identifier=None, title=None, description='',
                 plain_description=None, state='active', visibility='private'):
    creator = creator if creator is not None else current_user
    plain_description = (plain_description if plain_description is not None
                         else description)

    group = Group.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=plain_description,
        state=state,
        visibility=visibility,
    )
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
    per_page = (per_page if per_page is not None
                else current_app.config['RESULTS_PER_PAGE'])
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

def save_group_image(group, file_object):
    group.image_name = uuid4()
    filename = create_local_filename(str(group.image_name))
    if not save_thumbnail(filename, file_object):
        delete_group_image(group)

def delete_group_image(group):
    filename = create_local_filename(str(group.image_name))
    delete_thumbnail(filename)
    group.image_name = None
