# Collection Record Permissions Inheritance Plan

Goal: for record links and collection member adds, grant default record access at a per-member default level (initially member-level), unioned with any explicit record roles; no retroactive backfill beyond those events. Also add per-member collection record rules to bulk grant roles for that member's records in the collection.

Conventions:
- `[ ]` = pending
- `[x]` = completed
- Each section includes intent and a completion note placeholder.

## 0) Records <-> collections <-> permissions explainer
- Intent: align on vocabulary and the expected flow of access.
- Completion note: Updated to reflect default-share rules and union semantics.
- Explainer:
  - Collections manage membership and collection actions (link/unlink records, manage members, etc.).
  - Records have explicit record roles that control record access.
  - Record <-> collection links do not automatically grant access; access comes from explicit record roles or default-share writes.
  - Default-share writes happen on record link or member add events (member-level unless explicitly elevated).
  - Members can define per-collection rules for their own records; rule-based roles are written explicitly and union with existing roles.
  - Effective record access is the union of explicit record roles and collection-derived defaults (highest wins).
  - Public collection visibility does not grant record access; child-collection records are excluded.

## 1) Confirm scope and semantics
- [x] Decide default access level granted to other collection members when a record is linked.
  - Intent: avoid unintentionally granting destructive permissions (update/delete/permissions).
  - Completion note: Default share grants member-level record access to all current collection members, regardless of their collection role; higher access is explicit.
- [x] Decide who controls the default share level and scope.
  - Intent: align with data ownership expectations for records added by a member.
  - Completion note: Default share level is fixed at member-level and applies only to future links (no backfill).
- [x] Decide how new collection members access existing records.
  - Intent: avoid surprising access gaps for newly added members.
  - Completion note: New members receive member-level access to records already linked to the collection at the time they are added.
- [x] Decide whether public collection visibility implies record read access.
  - Intent: prevent accidental exposure of private records via public collections.
  - Completion note: Public collection visibility does not grant record access; access comes only from explicit record roles or default-share writes.
- [x] Decide whether default sharing applies only to directly linked records or also to child-collection records.
  - Intent: align with existing collection hierarchy rules and user expectations.
  - Completion note: Limit inheritance to directly linked records only (exclude child-collection records).
- [x] Decide collection record rule ownership and scope.
  - Intent: ensure rules align with record ownership expectations.
  - Completion note: Rules are authored by a collection member and apply only to records that member adds to the collection; rules can be applied retroactively when created.
- [x] Decide initial rule condition types.
  - Intent: keep the first iteration focused while matching the group rules UX.
  - Completion note: Start with username-pattern rules (identity type + wildcard), mirroring group member rules.

## 2) Tradeoffs and approach selection
- [x] Compare query-time default sharing vs write-time propagation.
  - Intent: weigh correctness, complexity, and performance.
  - Completion note: Choose write-time propagation so default shares are explicit on records; implement via explicit updates after record link creation.
  - Tradeoffs:
    - Query-time default sharing:
      - Pros: immediate effect for existing + future links, no backfill/migration, no role provenance tracking.
      - Cons: extra joins in permission checks and resource queries, potential performance impact on large datasets.
    - Write-time propagation:
      - Pros: simpler/faster permission queries at read time.
      - Cons: complex to maintain union semantics, needs provenance to avoid over-removal, heavy backfills on changes.
- [x] Decide how to handle role/link removals under union semantics.
  - Intent: avoid removing explicit record roles that are still valid via other collections or direct grants.
  - Completion note: Union semantics with highest role wins; removals require source tracking or recompute.

## 3) Backend implementation plan
- [x] Add per-member default share setting per collection.
  - Intent: allow members to control the default share level for records they add.
  - Completion note: Dropped for now; default share stays fixed at member-level with optional rule-based targeting.
- [x] Add a role-source table for record permissions derived from collection membership.
  - Intent: track why a record role exists so removals and unions are correct.
  - Completion note: Dropped for now in favor of recompute helpers; revisit if provenance is needed.
- [x] Add storage for collection record rules.
  - Intent: persist rule definitions for per-member bulk sharing.
  - Completion note: Added `collection_record_rule` table keyed by collection + rule owner, storing rule type, condition, and target record role.
- [x] Add schemas for collection record rules.
  - Intent: validate inputs and support API responses for the rules UI.
  - Completion note: Added `CollectionRecordRuleSchema` for rule listing/serialization.
- [x] Add a helper to recompute the effective record role for a subject+record.
  - Intent: ensure union semantics are applied consistently (highest role wins).
  - Completion note: Helper re-applies collection-derived access (member + rules) after manual record role removal.
- [x] Extend `has_permission` for `object_name == "record"` to allow collection-based access.
  - Intent: ensure record view endpoints and internal checks respect inherited permissions.
  - Completion note: No code change needed; write-time propagation creates explicit record roles used by `has_permission`.
- [x] Extend `get_permitted_objects` for records to union explicit record access with inherited access.
  - Intent: make record search, listing, and linked-resource queries include inherited access.
  - Completion note: No code change needed; explicit record roles are written at change time.
- [x] Filter inherited access to active collections (and optionally active records).
  - Intent: prevent deleted collections from granting access.
  - Completion note: Propagation and recompute now skip deleted records and inactive collections.
- [x] Decide behavior when collection roles change.
  - Intent: avoid implicit privilege escalations from collection role changes.
  - Completion note: Collection role changes do not grant record access; default sharing is applied only when a record is linked by a member.
- [x] Wire write-time updates for collection member additions.
  - Intent: grant default access to existing records when a member joins.
  - Completion note: member add propagates member-level record access; tests cover users/groups and no downgrade.
- [x] Wire write-time updates for collection member removals.
  - Intent: remove membership-derived record access when a member is removed from a collection.
  - Completion note: removal revokes member-level record roles when no other collection grants access; preserves explicit/higher roles and handles purge cleanup.
- [x] Wire write-time updates for record link additions.
  - Intent: keep record roles in sync when records are linked.
  - Completion note: when a member links a record, grant member-level record access to all current members; apply rule-based grants for the record owner.
- [x] Apply collection record rules on record link.
  - Intent: ensure rules affect newly linked records for the rule owner.
  - Completion note: apply rules when a record is linked; rule ownership is resolved via record creator due to lack of link provenance.
- [x] Apply collection record rules retroactively when created.
  - Intent: allow bulk application to existing records in the collection.
  - Completion note: retroactive apply iterates linked records created by the rule owner and grants the configured role.
- [x] Decide whether rules apply to new members joining later.
  - Intent: avoid ambiguity about whether rule conditions are re-evaluated on membership changes.
  - Completion note: Do not auto-apply rules on new member joins; rule owners can reapply retroactively when needed.
- [x] Wire write-time updates for record unlink.
  - Intent: keep record roles in sync when records are unlinked.
  - Completion note: unlink removes member-level record roles when no other linked collections grant access; explicit/higher roles preserved.
- [x] Decide whether to backfill existing links.
  - Intent: prevent unexpected access changes on existing records.
  - Completion note: No retroactive backfill for existing member+record pairs; only apply on future link/member events.

## 4) UX and messaging updates
- [x] Update the collections help text that states permissions are not inherited.
  - Intent: keep user guidance consistent with new behavior.
  - Completion note: Help text now states collection permissions are inherited by linked records.
- [x] Add a short note in the collection permissions UI about inherited record access.
  - Intent: set expectations for bulk record permission changes vs inherited permissions.
  - Completion note: Added help note that collection membership grants member-level access.
- [x] Label inherited roles in the record permissions list.
  - Intent: make it clear which roles come from collections.
  - Completion note: Added inherited badges with optional source collections in record roles.
- [x] Add a note when editing record permissions that inheritance is unioned.
  - Intent: avoid surprises when manual role changes do not remove inherited access.
  - Completion note: Added note that collection-based access is unioned with manual roles.
- [x] Add a "Rules" UI for collection record permissions.
  - Intent: let members define automation for their records in the collection.
  - Completion note: added rules tab, form, and list UI on collection permissions page.
- [x] Add rule help text and retroactive option.
  - Intent: explain how rules match and when they apply.
  - Completion note: help text documents username pattern matching and retroactive apply.
- [x] Restrict rule management to rule owners (and/or collection admins).
  - Intent: prevent users from modifying other members' record rules.
  - Completion note: rules tab is available to collection members; collection/admin tabs remain admin-only.

## 5) Tests and validation
- [x] Add tests for `has_permission` with default-share record access.
  - Intent: confirm a new record link grants member-level record access.
  - Completion note: record link grants read access but not update/delete; role stays member.
- [x] Add tests for new members receiving access to existing records.
  - Intent: confirm membership adds grant member-level access to already linked records.
  - Completion note: user/group membership grants member-level access without downgrading explicit roles.
- [x] Add tests for `get_permitted_objects` / `get_linked_resources` to include records via collection roles.
  - Intent: ensure collection membership affects record listings and searches.
  - Completion note: verified membership-derived access shows up in permitted and linked queries.
- [x] Add a test asserting public collections do not grant access to private records.
  - Intent: lock in the explicit-only inheritance rule.
  - Completion note: public collection visibility does not grant record access.
- [x] Add a test asserting child-collection records do not inherit permissions.
  - Intent: keep inheritance limited to direct record links only.
  - Completion note: parent collection membership does not grant access to child-linked records.
- [x] Add tests for admin/collaborator defaults.
  - Intent: confirm collection role does not elevate record access beyond member-level.
  - Completion note: admin/collaborator roles still grant only member-level record access by default.
- [x] Add tests for per-member default share settings.
  - Intent: confirm defaults are scoped to the linking member's records.
  - Completion note: Dropped with the per-member default share feature.
- [x] Add tests for collection record rules applying to new record links.
  - Intent: confirm rules grant the configured role when a new record is linked.
  - Completion note: rule owner links record, matching users receive rule role.
- [x] Add tests for retroactive rule application.
  - Intent: confirm rules can be applied across existing linked records.
  - Completion note: retroactive apply grants roles to existing records of the rule owner.
- [x] Add tests that rules do not affect records owned by other members.
  - Intent: enforce per-member scoping.
  - Completion note: rule only affects records created by the rule owner.
- [x] Add tests for rule removal cleanup.
  - Intent: ensure derived roles are removed without touching explicit roles.
  - Completion note: deleting a rule removes rule-derived record roles, downgrading to member for collection members.

## 6) Sketch
- [x] Draft a minimal flow sketch for permission resolution and query composition.
  - Intent: make the behavior easy to review before implementation.
  - Completion note: Sketch updated to reflect write-time propagation after link/role updates.

Sketch (conceptual):
```
on record link add by member M:
  level = member (fixed default)
  grant level to all current collection members (excluding M if already owner)
  apply M's collection record rules to the new record

on member add:
  grant member-level access to existing linked records

on member remove:
  remove collection-derived role sources for that member

on rule create (retroactive):
  apply rule to all existing linked records owned by the rule author

no backfill for existing links
```

## 7) Implementation notes (process)
- [x] Initial approach: ORM append events on collection/record relationships with `no_autoflush`.
  - Intent: auto-propagate roles on link creation without touching link helpers.
  - Outcome: hit autoflush/duplicate insert issues during link creation.
- [x] Cleaner approach: explicit propagation after successful `add_link`.
  - Intent: keep side effects centralized and avoid ORM event reentrancy.
  - Outcome: propagation is deterministic and avoids autoflush pitfalls.
- [x] Design shift: default-share for new links vs full role inheritance.
  - Intent: reduce surprise by limiting default access to member-level only.
  - Outcome: prior inheritance-based tests/implementation need revisiting under the new rule.
