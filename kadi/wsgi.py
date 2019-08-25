from kadi.app import create_app

app = create_app()

from kadi.api.models import AccessToken
from kadi.ext.db import db
from kadi.lib.db.revisions import Revision
from kadi.lib.db.tags import Tag
from kadi.modules.accounts.models import (
    Identity,
    LDAPIdentity,
    LocalIdentity,
    ShibIdentity,
    User,
)
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.notifications.models import Notification
from kadi.modules.permissions.models import Permission, Role
from kadi.modules.records.models import Chunk, File, Record
from kadi.modules.settings.models import MetadataTemplate
from kadi.modules.tasks.models import Task

@app.shell_context_processor
def shell_context():
    return {
        'db': db,
        'AccessToken': AccessToken,
        'Revision': Revision,
        'Tag': Tag,
        'Identity': Identity,
        'LDAPIdentity': LDAPIdentity,
        'LocalIdentity': LocalIdentity,
        'ShibIdentity': ShibIdentity,
        'User': User,
        'Collection': Collection,
        'Group': Group,
        'Notification': Notification,
        'Permission': Permission,
        'Role': Role,
        'Chunk': Chunk,
        'File': File,
        'Record': Record,
        'MetadataTemplate': MetadataTemplate,
        'Task': Task,
    }
