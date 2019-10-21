from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.models import Permission


def test_permissions(app, db, new_user):
    user = new_user()
    p = Permission.create(action='read', object='record', object_id=None)

    user.permissions.append(p)
    db.session.commit()

    assert has_permission(user, 'read', 'record', 1)
    assert has_permission(user, 'read', 'record', 2)
