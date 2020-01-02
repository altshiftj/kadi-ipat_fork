"""This package contains all code relevant for access permissions.

Access permissions are currently managed in the application layer only and are
used to manage access to records, collections, users, etc. They consist of
fine-grained permissions each associating an action (like *read* or *write*)
with a specific object instances, each identified by its type and ID. Multiple
of such permissions can be grouped together to roles, which are again
associated with specific objects. Roles that are not associated with an object
are global (or system) roles. Such roles can group multiple permissions
spanning multiple object types and instances together. Currently, roles are not
modifiable, there are set system roles as well as roles for each object type.
Permissions to do specific actions may also be granted through other means,
e.g. when setting the visibility of a record.

See also :class:`.Permission` and :class:`.Role`.
"""
