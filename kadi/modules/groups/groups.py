from uuid import uuid4

from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from .models import Group
from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db.utils import update_object
from kadi.lib.objects.utils import sort_objects
from kadi.lib.storage.images import (
    create_local_filepath,
    delete_thumbnail,
    save_thumbnail,
)
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    get_user_roles,
    setup_default_object_permissions,
)

def create_group(creator=None, identifier=None, title=None, description='',
                 state='active', visibility='private'):
    creator = creator if creator is not None else current_user

    group = Group.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=strip_markdown(description),
        state=state,
        visibility=visibility,
    )

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return None

    setup_default_object_permissions(group, creator, 'admin')

    return group

def update_group(group, description=None, **kwargs):
    update_object(group, **kwargs)

    if description is not None:
        group.description = description
        group.plain_description = strip_markdown(description)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    return True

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
    per_page = per_page if per_page is not None else 10
    if query:
        ids = [obj.id for obj in groups_query]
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

def get_user_groups(user=None):
    # Group membership currently works through roles. As long as a user has any
    # role inside a group, he is a member of it (while user.groups only
    # contains groups that the user created themselves).
    user = user if user is not None else current_user

    user_roles = get_user_roles('group', user_ids=[user.id])
    user_group_ids = [role.object_id for _, role in user_roles]

    groups = Group.query.filter(Group.id.in_(user_group_ids)).active()

    return groups

def save_group_image(group, file_object):
    group.image_name = uuid4()
    filepath = create_local_filepath(str(group.image_name))
    if not save_thumbnail(filepath, file_object):
        delete_group_image(group)

def delete_group_image(group):
    filepath = create_local_filepath(str(group.image_name))
    delete_thumbnail(filepath)
    group.image_name = None
