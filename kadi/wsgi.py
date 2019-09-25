from kadi.app import create_app


app = create_app()


from kadi.ext.db import db
from kadi.lib.revisions.models import Revision
from kadi.lib.tags.models import Tag
from kadi.lib.tasks.models import Task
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
from kadi.modules.settings.models import AccessToken, MetadataTemplate


@app.shell_context_processor
def shell_context():
    return {
        'db': db,
        'Revision': Revision,
        'Tag': Tag,
        'Task': Task,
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
        'AccessToken': AccessToken,
        'MetadataTemplate': MetadataTemplate,
    }
