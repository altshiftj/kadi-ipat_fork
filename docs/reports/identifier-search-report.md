# Identifier-Only Search Behavior and Options

This report addresses the request to search only by identifiers (substring match) and explains why current searches return broader results. It is based on the search implementation in this repository; the kadi-apy client is not in this repo, so the analysis assumes it calls the public search endpoints.

## What happens today (and why it feels too broad)
- The public search endpoints (`GET /records`, `/collections`, `/groups`, `/templates`) all route to a shared search builder that queries multiple fields at once: identifier, title, and plain description.
- For records, extra metadata can also be queried, but only when the `extras` parameter is provided. Without `extras`, the search still includes `plain_description`, so record metadata content is a valid hit.
- The search uses fuzzy matching and trigrams, which expand matches further.

Relevant code paths:
- Core ES query builder: `kadi/lib/resources/utils.py` (`search_resources`).
  - Quoted search uses `multi_match` phrase across `identifier.text`, `title.text`, `plain_description`.
  - Unquoted search uses boosted `multi_match` plus fuzzy `multi_match` across identifier/title/description.
- Record search wrapper: `kadi/modules/records/utils.py` (`search_records`) builds permission filters and optionally an `extras` query, then calls `search_resources`.
- Mappings: `kadi/lib/resources/mappings.py` defines identifier/title/description fields and uses a trigram analyzer for identifier/title. Records add nested `extras_*` fields in `kadi/modules/records/mappings.py`.

Because `search_resources` always targets identifier, title, and description together, a query that you intended for identifiers alone will still match on title/description. This is expected behavior given the current query construction.

## Is identifier-only substring search supported now?
- Exact identifier lookup is available via dedicated endpoints like `GET /records/identifier/<identifier>`, but that is an exact match, not a substring search.
- There is no query parameter that limits search to identifier only.
- The current ES query does not offer a "search only identifier" switch, so substring queries are applied across multiple fields.

## Why identifier substring matches also hit non-identifier fields
- Identifier fields are indexed with a trigram analyzer (3-gram). This makes substring matches work for identifier values (for queries length >= 3).
- The query is a multi-field `multi_match`, so the same substring is also applied to title and description (and fuzziness adds additional matches).

## Options to add identifier-only substring search

### Option A: Add an identifier-only query parameter
Add a new query parameter (e.g., `identifier_query` or `identifier_contains`) to the resource search endpoints and handle it in `search_resources`.

Implementation sketch:
- In `kadi/lib/resources/utils.py::search_resources`, accept `identifier_query`.
- If `identifier_query` is present:
  - Build an ES query that only targets identifier fields.
  - Combine it with `extra_es_query` (records) using `bool must`.
- For substring semantics:
  - Use `match` on the `identifier` field (trigram analyzer). This supports substring matches for terms length >= 3.
  - For very short terms (< 3), consider `prefix` on `identifier.keyword` (prefix-only) or `wildcard` on `identifier.keyword` (true substring but more expensive). If using wildcard, consider `case_insensitive: true`.

Pros:
- Minimal change to existing UI and API (kadi-apy can pass a new param).
- Reuses existing mappings (no reindex required).

Cons:
- Substring matching for queries shorter than 3 chars needs a fallback.
- Wildcard queries can be slow on large indices.

### Option B: Add a search toggle (identifier-only) instead of a new query param
Add a boolean param like `identifier_only=true` to the existing `query` flow.

Implementation sketch:
- In `search_resources`, if `identifier_only` is true, build a query that targets identifier fields only and ignores title/description.

Pros:
- Keeps API surface small.
- Consistent behavior across resource types.

Cons:
- Requires frontend changes if you want a UI toggle.

### Option C: Dedicated endpoint for identifier substring search
Introduce a new endpoint such as `GET /records/search/identifier` that runs an identifier-only query.

Pros:
- Very explicit; reduces ambiguity.

Cons:
- More endpoints to maintain; may duplicate logic.

## Notes on behavior details and edge cases
- Trigram analyzer means substring matching is reliable for 3+ character queries; shorter queries will not tokenize and may return no results unless a fallback query is added.
- Identifier exact match can be done via `identifier.keyword` (term query) if you want exact case-sensitive matching.
- If `ELASTICSEARCH_ENABLE_FALLBACK` is enabled, identifier-only behavior should be mirrored in the SQL fallback path (e.g., `identifier.ilike('%term%')`). Otherwise fallback results will not match ES behavior.

## Suggested next steps
- Decide on API design: new param (`identifier_query`) vs toggle (`identifier_only`).
- Implement identifier-only query logic in `kadi/lib/resources/utils.py` and wire it through the resource endpoints.
- Add tests for identifier-only behavior in `tests/modules/*/test_api.py` or new search-focused tests.
- Update documentation (API param list) if this is intended for external usage via kadi-apy.
