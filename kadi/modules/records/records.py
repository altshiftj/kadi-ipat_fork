from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from .models import File, Record
from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db.tags import Tag
from kadi.lib.db.utils import update_object
from kadi.lib.objects.utils import sort_objects
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    setup_default_object_permissions,
)

def create_record(creator=None, identifier=None, title=None, description='',
                  extras=None, tags=None, state='active',
                  visibility='private'):
    creator = creator if creator is not None else current_user

    record = Record.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=strip_markdown(description),
        extras=extras,
        state=state,
        visibility=visibility,
    )

    if tags is not None:
        Tag.tag_object(record, tags)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return None

    setup_default_object_permissions(record, creator, 'admin')

    return record

def update_record(record, description=None, tags=None, **kwargs):
    update_object(record, **kwargs)

    if description is not None:
        record.description = description
        record.plain_description = strip_markdown(description)

    if tags is not None:
        Tag.tag_object(record, tags)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    return True

def search_records(query=None, sort=None, tags=None, mimetypes=None, page=None,
                   per_page=None, records_query=None):
    if not records_query:
        records_query = get_permitted_objects(current_user, 'read', 'record') \
            .active()

    # Filter records by mimetypes.
    if mimetypes:
        records_query = records_query \
            .join(Record.files) \
            .filter(File.mimetype.in_(mimetypes), File.state == 'active') \
            .distinct()

    # Filter records by tags.
    if tags:
        records_query = records_query \
            .join(Record.tags) \
            .filter(Tag.name.in_(tags)) \
            .distinct()

    # Sort records by criterion.
    records_query = records_query.order_by(Record.created_at.desc())
    if not query or sort != 'relevance':
        records_query = sort_objects(Record, records_query, sort)

    # Filter records by query and paginate.
    per_page = per_page if per_page is not None else 10
    if query:
        ids = [obj.id for obj in records_query]
        ids, total_records = Record.search(
            query,
            page=page,
            per_page=per_page,
            filter_ids=ids,
            ids_only=True,
        )
        records = records_query.filter(Record.id.in_(ids)).all()
    else:
        paginated_records = records_query.paginate(page, per_page, False)
        total_records = paginated_records.total
        records = paginated_records.items

    return records, total_records
