from kadi.modules.permissions.models import Permission
from kadi.modules.permissions.permissions import has_permission
from kadi.modules.users.models import User

def test_permissions(app, db, new_user):
    user = new_user()
    p = Permission(action='read', object='record', object_id=None)

    user.permissions.append(p)
    db.session.add(user)
    db.session.commit()

    assert has_permission(user, 'read', 'record', 1)
    assert has_permission(user, 'read', 'record', 2)
