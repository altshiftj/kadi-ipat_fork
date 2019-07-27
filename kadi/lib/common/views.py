from kadi.lib.common.objects import add_object_link
from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.accounts.models import User
from kadi.modules.permissions.permissions import add_role

def add_object_links(model, relationship, object_ids):
    objects = model.query.filter(
        model.id.in_(object_ids),
        model.state == 'active',
    )

    for obj in objects:
        try:
            add_object_link(relationship, obj)
        except KadiPermissionError:
            pass

def add_roles(model, subject_ids, obj, role):
    subjects = model.query.filter(model.id.in_(subject_ids))
    for subject in subjects:
        if model != User or subject != obj.creator:
            try:
                add_role(subject, obj.__tablename__, obj.id, role)
            except ValueError:
                pass
