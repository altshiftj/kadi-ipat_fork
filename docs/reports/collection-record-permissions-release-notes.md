# Collection Record Permissions Release Notes

## PR Body
Title: Collection record access inheritance + record-permission rules

Motivation:
- Users expect collection membership to grant access to linked records.
- Reduce manual per-record sharing while keeping explicit permissions and safety.

What changed:
- Write-time member-level record access on link/member events, with cleanup on removal/unlink.
- Collection record permission rules (username-pattern), retroactive apply, and cleanup.
- Inherited access labeling in record roles plus UI/help messaging updates.
- Active-only filtering for inherited access.

Testing:
- Full test suite (user-reported all green).
- Targeted tests added/updated for inheritance, rules, UI notes, and API labels.

Notes:
- Frontend rebuild skipped per request.

## Release Notes
- Collections now grant member-level access to linked records by default; removals/unlinks clean up derived access without touching explicit roles.
- Members can define collection record permission rules (username patterns) with optional retroactive apply.
- Record permissions UI shows inherited roles and warns that collection-based access is unioned; help text updated accordingly.
