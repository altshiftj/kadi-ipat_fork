# Identifier-Only Search Field (Advanced Filters) Plan

Goal: move the `identifier_contains` input out of the main search bar and into the filter panel across records, collections, groups, and templates while keeping URL-param behavior intact.

Conventions:
- `[ ]` = pending
- `[x]` = completed
- Each section includes intent and a completion note placeholder.

## 1) Locate filter UI and decide component approach
- [x] Confirm where filters are rendered in each list page.
  - Intent: anchor changes to the existing filter panel in `kadi/modules/*/templates/*/*.html`.
  - Completion note: Filters live under the "Toggle filters" section in `kadi/modules/records/templates/records/records.html`,
    `kadi/modules/collections/templates/collections/collections.html`,
    `kadi/modules/groups/templates/groups/groups.html`,
    `kadi/modules/templates/templates/templates/templates.html`.
- [x] Decide whether to extend `SearchFilter.vue` for single-value text input or introduce a new `SearchTextFilter` component.
  - Intent: `identifier_contains` is a single substring param, so we need replace-not-append semantics and a UX that fits the filter cards.
  - Completion note: Use a new `SearchTextFilter.vue` component to avoid multi-value behavior in `SearchFilter.vue`.
- [x] Confirm whether the identifier filter should be hidden for external instance searches.
  - Intent: avoid federated queries failing on older instances if the param is unsupported.
  - Completion note: Keep it visible for external searches; unknown qparams are ignored and this matches other filter patterns.

## 2) TDD: update placement expectations
- [x] Update `tests/frontend/test_identifier_contains.py` to assert the identifier field is in the filter panel and not in `SearchForm.vue`.
  - Intent: lock the new UI placement before implementation.
  - Completion note: Test now requires `identifier_contains` in filter templates and asserts it is absent from `SearchForm.vue`.

## 3) Implement filter UI wiring
- [x] Add the identifier filter field to each list template.
  - Intent: put the control under the existing "Toggle filters" panel in
    `kadi/modules/records/templates/records/records.html`,
    `kadi/modules/collections/templates/collections/collections.html`,
    `kadi/modules/groups/templates/groups/groups.html`,
    `kadi/modules/templates/templates/templates/templates.html`.
  - Completion note: Added `<search-text-filter>` blocks with `identifier_contains` in each filter panel.
- [x] Remove the identifier-only input from `SearchForm.vue` and its URL-param state handling.
  - Intent: avoid duplicate controls and keep the main search bar focused.
  - Completion note: Removed the identifier input group and related state from `SearchForm.vue`.
- [x] Ensure the filter control writes `identifier_contains` via URL params and triggers search.
  - Intent: preserve the existing backend behavior and <3 character rule handling.
  - Completion note: Added new `SearchTextFilter.vue` that sets/removes the query param and emits `search`.

## 4) Copy and localization
- [x] Add filter title/placeholder strings (if needed) consistent with other filters.
  - Intent: keep wording consistent with the existing filter labels.
  - Completion note: Added `{% trans %}Filter by identifier{% endtrans %}` and `{% trans %}Enter identifier substring{% endtrans %}` in templates.

## 5) Validate end-to-end behavior
- [x] Rebuild assets and verify the filter appears in the UI, triggers search, and is saved in URLs.
  - Intent: confirm the workflow matches the earlier identifier-only behavior.
  - Completion note: Rebuilt assets, ran the frontend test, and verified the filter works in the UI.
