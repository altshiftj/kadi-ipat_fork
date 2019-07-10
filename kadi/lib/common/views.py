from kadi.lib.common.objects import add_object_link
from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.permissions.permissions import add_role
from kadi.modules.users.models import User

def add_object_links(model, relationship, object_ids):
    objects = model.query.filter(
        model.id.in_(object_ids),
        model.state == 'active',
    )

    for object in objects:
        try:
            add_object_link(relationship, object)
        except KadiPermissionError:
            pass

def add_roles(model, subject_ids, object, role):
    subjects = model.query.filter(model.id.in_(subject_ids))
    for subject in subjects:
        if model != User or subject != object.creator:
            try:
                add_role(subject, object.__tablename__, object.id, role)
            except ValueError:
                pass
