# Identifier-Only Search Field (Frontend) Plan

Goal: add an identifier-only search input to the search sections (records, collections, groups, templates) following existing UI conventions and URL-param patterns.

Conventions:
- `[ ]` = pending
- `[x]` = completed
- Each section includes intent and a completion note placeholder.

## 1) Scope and behavior
- [x] Confirm the UI location and expected behavior.
  - Intent: ensure the field is consistent with SearchForm conventions and does not alter the existing `query` search.
  - Completion note: Add a secondary input in `SearchForm.vue` that writes `identifier_contains` to the URL without changing the main `query`.
- [x] Decide the exact param name and placeholder copy.
  - Intent: match the backend API (`identifier_contains`) and provide clear user guidance.
  - Completion note: Use param `identifier_contains` and placeholder text `Search identifier only`.

## 2) TDD: UI/URL behavior tests
- [x] Add a frontend test (or minimal harness) that validates URL param updates for `identifier_contains`.
  - Intent: lock in behavior before implementation.
  - Completion note: Added `tests/frontend/test_identifier_contains.py` to assert presence of `identifier_contains` wiring and placeholder text.

## 3) Implement the input in SearchForm
- [x] Add state + URL param handling for `identifier_contains` in `SearchForm.vue`.
  - Intent: ensure the field uses the same set/remove/replaceState conventions as `query`.
  - Completion note: Added `identifierContains` state, URL param sync, and beforeMount initialization.
- [x] Update search-change guard to include the new param.
  - Intent: avoid redundant searches while still reacting to identifier changes.
  - Completion note: Guard now considers `identifierContains`.
- [x] Add UI elements (input, clear button, enter-to-search).
  - Intent: follow established input-group styling and interactions.
  - Completion note: Added an identifier-only input group with clear button and enter-to-search.

## 4) i18n and labels
- [x] Add translation string(s) for the identifier-only placeholder/label.
  - Intent: keep UI consistent with existing localized labels.
  - Completion note: Added `$t('Search identifier only')` placeholder in `SearchForm.vue`.

## 5) Validate
- [ ] Confirm that SearchResults forwards `identifier_contains` to the API (via URL params).
  - Intent: ensure the new field affects backend queries without extra wiring.
  - Completion note: TBD
- [ ] Verify saved searches include the new param.
  - Intent: keep feature parity with existing search fields.
  - Completion note: TBD
