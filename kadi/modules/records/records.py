from flask import current_app
from flask_login import current_user

from .models import File, Record
from kadi.ext.db import db
from kadi.lib.common.objects import filter_objects_by_group, sort_objects
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    setup_default_object_permissions,
)

def create_record(creator=None, identifier=None, title=None, description='',
                  plain_description=None, extras=[], state='active',
                  visibility='private'):
    creator = creator if creator is not None else current_user
    plain_description = (plain_description if plain_description is not None
                         else description)

    record = Record.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=plain_description,
        extras=extras,
        state=state,
        visibility=visibility,
    )
    db.session.flush()

    setup_default_object_permissions(record, creator, 'admin')

    return record

def search_records(query=None, groups=None, mimetypes=None, sort=None,
                   page=None, per_page=None, records_query=None,
                   groups_query=None):
    if not records_query:
        records_query = get_permitted_objects(current_user, 'read', 'record') \
            .active()

    # Filter records by groups.
    if groups:
        records_query = filter_objects_by_group(
            records_query,
            Record.groups,
            identifiers=groups,
            groups_query=groups_query,
        )

    # Filter records by mimetypes.
    if mimetypes:
        records_query = records_query \
            .join(Record.files) \
            .filter(File.mimetype.in_(mimetypes), File.state == 'active')

    # Sort records by criterion.
    records_query = records_query.order_by(Record.created_at.desc())
    if not query or sort != 'relevance':
        records_query = sort_objects(Record, records_query, sort)

    # Filter records by query and paginate.
    per_page = (per_page if per_page is not None
                else current_app.config['RESULTS_PER_PAGE'])
    if query:
        ids = [obj.id for obj in records_query.with_entities(Record.id)]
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
