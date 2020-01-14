from contextlib import contextmanager

from flask_pluginengine import Plugin
from marshmallow import ValidationError
from sqlalchemy.orm.attributes import flag_modified

from kadi.ext.db import db
from kadi.lib.extras import ExtraSchema
from kadi.lib.revisions.utils import revision_context
from kadi.lib.storage.core import create_filepath, create_storage
from kadi.lib.utils import find_dict_in_list
from kadi.modules.records.core import create_record
from kadi.modules.records.files import open_file as _open_file
from kadi.modules.records.models import File


class KadiPlugin(Plugin):
    """Kadi plugin base class.

    Plugins should not inherit this class directly, but rather one of the
    specific base classes.
    """


class CalculationTool(KadiPlugin):
    """Base class for prototypical calculation tools.

    Provides some helper methods to make interacting with resources easier for
    tools without needing to know too much about the internals.

    Note: This is mainly to show off how future calculation tools might work
    (as part of the whole analysis workflow) and will be replaced/revised later
    on along with most other code in this package relating to the calculation
    tools.
    """

    args = []

    @classmethod
    @contextmanager
    def open_file(cls, file, mode='rb'):
        with _open_file(
                    str(file.id),
                    mode=mode,
                    storage_type=file.storage_type,
                ) as file:
            yield file

    @classmethod
    def add_extra(cls, record, **kwargs):
        try:
            extra = ExtraSchema().load(kwargs)
        except ValidationError:
            return False

        if find_dict_in_list(record.extras, 'key', extra['key']) is None:
            record.extras.append(extra)
            flag_modified(record, 'extras')
            return True

        return False

    @classmethod
    def add_record(cls, creator=None, identifier=None, title=None,
                   description='', tags=None, visibility='private'):
        record = create_record(
            creator=creator,
            identifier=identifier,
            title=title,
            description=description,
            tags=tags,
            visibility=visibility
        )

        return record

    @classmethod
    def add_file(cls, file_object, record=None, creator=None, name=None,
                 description=''):
        with revision_context(None):
            file = File.create(
                record=record,
                creator=creator,
                name=name,
                chunk_count=0,
                description=description,
                state='inactive',
                size=0,
            )
            db.session.flush()

        filepath = create_filepath(str(file.id))
        storage = create_storage()

        storage.save(filepath, file_object)

        file.checksum = storage.get_checksum(filepath)
        file.magic_mimetype = storage.get_mimetype(filepath)
        file.size = storage.get_size(filepath)

        file.state = 'active'
        db.session.flush()

        return file

    def calculate(self, record, args, creator, task):
        pass
