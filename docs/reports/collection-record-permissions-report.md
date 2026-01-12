# Collection vs Record Permissions (Current Behavior)

This report summarizes how collection membership relates to record visibility today, with pointers to the relevant code and UI.

## Summary
- Collection roles and record roles are stored and checked independently; there is no inheritance from a collection to its linked records.
- Adding a user to a collection grants access to the collection itself, but does not automatically grant access to any records inside it.
- There is a dedicated bulk-permissions UI for linked records, which applies record roles after the fact (and only to records the current user can manage).

## Permission model (no cross-resource inheritance)
- Permissions are evaluated per object type via `kadi/lib/permissions/core.py` using `object_name` and `object_id`; there is no logic that maps collection roles onto record roles.
- Collections and records define their own roles and actions in their respective models:
  - `kadi/modules/collections/models.py`
  - `kadi/modules/records/models.py`
- Both resource types share role names (`member`, `collaborator`, `editor`, `admin`), but those roles are stored separately per resource and are not linked.

## Record visibility inside collections
- Collection records are fetched via `GET /collections/<id>/records` in `kadi/modules/collections/api/public/get.py`.
  - The endpoint requires `collection.read` and `record.read` scopes and checks `permission_required("read", "collection", id)`.
  - The actual record list comes from `get_linked_resources` or `get_child_collection_records`, both of which filter records by the caller's record permissions.
- `kadi/lib/resources/utils.py::get_linked_resources` intersects linked records with `get_permitted_objects(user, "read", "record")`, plus any extra action filters.
- `kadi/modules/collections/utils.py::get_child_collection_records` first filters child collections by collection read permission and then intersects records by record read permission.
- The collection overview UI uses the same API endpoint (`kadi/modules/collections/views.py` sets `get_records_endpoint`), so the visible records list reflects record permissions, not just collection membership.

## Bulk permissions UI for linked records
- The collection permissions screen has a second tab for linked records: `kadi/modules/collections/templates/collections/manage_permissions.html`.
- Submitting the "Linked records" form (`UpdateRecordsRolesForm`) runs `manage_permissions` in `kadi/modules/collections/views.py`, which:
  - Selects only records where the user has the `permissions` action (`get_permitted_objects(current_user, "permissions", "record")`).
  - Applies role changes via `update_roles` from `kadi/lib/resources/views.py`.
- The user-facing help explicitly states the non-inheritance behavior in `kadi/modules/main/templates/main/snippets/help/collections.html`.

## Tests that codify the behavior
- `tests/modules/collections/test_utils.py::test_get_child_collection_records` shows that record access is evaluated independently of collection access.
- `tests/lib/resources/test_utils.py::test_get_linked_resources` verifies that linked resources are filtered by the caller's permissions for the linked resource type.
