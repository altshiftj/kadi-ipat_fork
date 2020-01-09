import json

from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from .models import File, Record
from .schemas import FileSchema, RecordSchema
from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db import update_object
from kadi.lib.objects.utils import search_objects
from kadi.lib.tags.models import Tag
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.utils import setup_default_object_permissions


def create_record(*, identifier, title, creator=None, description='',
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

    try:
        if tags is not None:
            Tag.tag_object(record, tags)

        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return None

    setup_default_object_permissions(record, creator, 'admin')

    return record


def update_record(record, tags=None, **kwargs):
    update_object(record, **kwargs)

    if 'description' in kwargs:
        record.plain_description = strip_markdown(kwargs['description'])

    try:
        if tags is not None:
            Tag.tag_object(record, tags)

        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    return True


def search_records(query='', sort='_score', page=1, per_page=10, tags=None,
                   mimetypes=None, records_query=None):
    if not records_query:
        records_query = get_permitted_objects(current_user, 'read', 'record') \
            .active()

    if mimetypes:
        records_query = records_query \
            .join(Record.files) \
            .filter(File.mimetype.in_(mimetypes), File.state == 'active') \
            .distinct()

    if tags:
        records_query = records_query \
            .join(Record.tags) \
            .filter(Tag.name.in_(tags)) \
            .distinct()

    return search_objects(
        Record,
        query=query,
        page=page,
        per_page=per_page,
        sort=sort,
        filter_ids=[r.id for r in records_query],
    )


def get_export_data(record, export_type, jsonify=True):
    if export_type == 'json':
        schema = RecordSchema(exclude=['_actions', '_links', 'creator',
                                       'plain_description'])
        data = schema.dump(record)

        schema = FileSchema(
            record,
            many=True,
            exclude=['_actions', '_links', 'creator'],
        )
        data['files'] = schema.dump(record.active_files)

        if jsonify:
            return json.dumps(
                data,
                indent=2,
                sort_keys=True,
                ensure_ascii=False,
            )
        return data
    else:
        return None
