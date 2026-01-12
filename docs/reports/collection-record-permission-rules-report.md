# Collection Record Permission Rules (Existing Patterns)

This report describes the existing “rule-based” permission tooling (group member rules) and the current collection/record bulk-permissions flow, as context for a collection-record rule feature.

## Summary
- Rule-based role assignment exists today only for groups (Manage members → Rules tab).
- Rules are stored as `RoleRule` records with a `username` condition and applied via background tasks.
- Collections already support bulk-permission changes for linked records, but only manual, one-off updates (no automation or rules).

## Group rule UI (Manage members → Rules)
- Location: `kadi/modules/groups/templates/groups/manage_members.html` includes a “Rules” tab.
- Form UI: `kadi/modules/groups/templates/groups/snippets/manage_member_rules.html`.
  - Inputs: role selection, account type, username pattern with `*` wildcards, optional “Apply retroactively”.
  - Help text explains username-based matching and retroactive application.
  - Existing rules are listed via `dynamic-pagination`; each has a remove button.

## Group rule backend wiring
- View handler: `kadi/modules/groups/views.py::manage_members`.
  - `tab=rules` uses `AddRulesForm` from `kadi/modules/groups/forms.py`.
  - On submit, calls `create_username_role_rule(...)` and optionally `start_apply_role_rules_task(...)` when retroactive is checked.
- Rule listing API: `kadi/modules/groups/api/internal/get.py::get_group_role_rules`.
  - Uses `get_role_rules(...)` and `RoleRuleSchema` for pagination.
- Rule removal API: `kadi/modules/groups/api/internal/delete.py::remove_group_role_rule`.
  - Uses `remove_role_rule(...)`.

## Role rule model + application behavior
- Model: `kadi/lib/permissions/models.py::RoleRule`.
  - Fields: `role_id`, `type`, `condition` (JSON), `created_at`.
  - Only rule type is `username` (`RoleRuleType.USERNAME`).
- Creation helper: `kadi/lib/permissions/utils.py::create_username_role_rule`.
  - `condition` contains `{identity_type, pattern}`; pattern supports `*` wildcards.
- Apply logic: `kadi/lib/permissions/core.py::apply_role_rule`.
  - Uses identity provider config, converts wildcard patterns for a `LIKE` query, then adds roles to matching users.
- Auto-apply on registration: `kadi/modules/accounts/providers/core.py::BaseProvider.create_identity`.
  - Triggers `start_apply_role_rules_task(user=...)` so new users get matching rules.

## Collections: current bulk record permissions (manual, no rules)
- UI: `kadi/modules/collections/templates/collections/manage_permissions.html` has a “Linked records” tab.
- Bulk form: `kadi/modules/collections/templates/collections/snippets/manage_record_permissions.html`.
  - Users select one or more users/groups + roles, then apply to all linked records they can manage.
- Backend: `kadi/modules/collections/views.py::manage_permissions`.
  - Iterates linked records and runs `update_roles(record, ...)` for each.
  - No rule storage, automation, or per-user defaults in the current flow.

## Gap for collection-record rules
- No rule UI or API exists for collections/records today; only groups have rule-based role assignment.
- The `RoleRule` model and task system are generic, but only group routes/templates currently expose them.
