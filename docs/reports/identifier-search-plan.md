# Identifier-Only Search Plan (Checklist)

Goal: add an explicit identifier-only substring search path without changing existing `query` semantics.

Conventions for this checklist:
- `[ ]` = pending
- `[x]` = completed
- Each section includes a short justification and a completion note placeholder.

## 1) Confirm API surface and behavior
- [x] Decide the new query param name (chosen: `identifier_contains`).
  - Justification: explicit naming avoids ambiguity with the existing `query` parameter.
  - Completion note: Use `identifier_contains` as the identifier-only substring search parameter.
- [x] Define exact matching semantics (case sensitivity, min length handling, fallback strategy for < 3 chars).
  - Justification: trigram indexing works for 3+ characters; shorter inputs need a defined behavior.
  - Completion note: For length >= 3, use ES trigram `match` on `identifier`; for length < 3, follow existing short-query precedent with `match_phrase_prefix` on `identifier.text` (prefix semantics). SQL fallback should mirror this with `identifier ILIKE '%term%'` for >= 3 and `identifier ILIKE 'term%'` for < 3.

## 2) Wire the param through API endpoints
- [x] Add the param to resource search endpoints:
  - `GET /records` (`kadi/modules/records/api/public/get.py`)
  - `GET /collections` (`kadi/modules/collections/api/public/get.py`)
  - `GET /groups` (`kadi/modules/groups/api/public/get.py`)
  - `GET /templates` (`kadi/modules/templates/api/public/get.py`)
  - Justification: ensures kadi-apy can use the new identifier-only search across resources.
  - Completion note: Added `identifier_contains` qparam and wired it into all four public search endpoints.

## 3) Implement ES query logic
- [x] Extend `kadi/lib/resources/utils.py::search_resources` to accept `identifier_contains` and build an identifier-only ES query when provided.
  - Justification: `search_resources` centralizes ES query construction for all resources.
  - Completion note: Implemented identifier-only query construction and combined it with `extra_es_query` when present.
- [x] Choose the ES query type:
  - For length >= 3: `match` on `identifier` (trigram analyzer).
  - For length < 3: `match_phrase_prefix` on `identifier.text` to align with existing short-query behavior.
  - Justification: matches intended substring behavior while managing performance constraints and consistency with existing short-query logic.
  - Completion note: Added `match` vs `match_phrase_prefix` branching based on input length.
- [x] Combine with `extra_es_query` for records (bool `must`).
  - Justification: keeps extra metadata filtering compatible with identifier-only search.
  - Completion note: `search_resources` now combines any identifier-only query with `extra_es_query` using `bool must`.

## 4) SQL fallback parity (if enabled)
- [x] Update the SQL fallback path in `search_resources` to mirror identifier-only semantics (substring for >= 3 chars, prefix for < 3).
  - Justification: ensures consistent behavior when Elasticsearch is unavailable and fallback is enabled.
  - Completion note: Added identifier-only filtering to the fallback SQL query with length-aware `ILIKE` behavior.

## 5) Add tests (TDD)
- [x] Write failing tests for identifier-only search via `identifier_contains`:
  - Records: identifier substring matches only identifiers, not title/description.
  - Other resources: same identifier-only behavior.
  - Short query behavior (< 3 chars) matches the chosen strategy.
  - Justification: protects the new feature and prevents regressions in search semantics.
  - Completion note: Added failing tests covering `search_resources` query construction and `search_*` pass-through for records, collections, groups, and templates.
- [x] Update/extend fixtures for ES mocking if required (`tests/fixtures/core.py`).
  - Justification: makes tests deterministic without a live ES instance.
  - Completion note: No changes needed; tests either capture the ES query object or monkeypatch `search_resources`, and the existing ES fixture already stubs search calls.

## 6) Documentation updates
- [x] Update API docs to mention the new param and its behavior.
  - Justification: external users (kadi-apy) need to know how to use identifier-only search.
  - Completion note: Added a note in `docs/source/httpapi/endpoints/v1.rst` describing `identifier_contains` and its short-query behavior.

## 7) Validate and polish
- [x] Ensure lint/tests pass for changed files.
  - Justification: keep CI green and maintain project quality.
  - Completion note: Tests reported passing in local run.
- [x] Review for backward compatibility (existing `query` behavior unchanged).
  - Justification: avoid unexpected changes for current users.
  - Completion note: Existing `query` path is unchanged; identifier-only search is opt-in via `identifier_contains`.

## 8) Follow-on tasks
- [ ] Update kadi-apy to surface `identifier_contains`.
  - Justification: client library should expose the new API capability.
  - Completion note: TBD
- [ ] Add a brief entry to `HISTORY.md`.
  - Justification: ensure changelog visibility for the new search parameter.
  - Completion note: TBD
- [ ] Run the full test suite for a CI-style confirmation.
  - Justification: validate against broader regressions beyond the focused tests.
  - Completion note: TBD
