from kadi.modules.permissions.models import Permission
from kadi.modules.permissions.permissions import has_permission

def test_permissions(app, db, new_user):
    user = new_user()
    p = Permission.create(action='read', object='record', object_id=None)

    user.permissions.append(p)
    db.session.add(user)
    db.session.commit()

    assert has_permission(user, 'read', 'record', 1)
    assert has_permission(user, 'read', 'record', 2)
