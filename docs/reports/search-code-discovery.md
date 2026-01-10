# Search Code Discovery

This report summarizes where search functionality lives in the codebase and how the main flows work (backend indexing/querying, API endpoints, and frontend UI).

## High-level architecture
- Full-text search is backed by Elasticsearch via `elasticsearch-py` + `elasticsearch-dsl`.
- Searchable models inherit `SearchableMixin`, which wires SQLAlchemy events to index updates.
- Resource search builds Elasticsearch DSL queries, then uses the result IDs to fetch SQLAlchemy objects in result order.
- There is also a separate "quick search" in the navbar that uses SQL `ILIKE` and does **not** rely on Elasticsearch.

## Backend: Elasticsearch client + index management
- Client wrapper: `kadi/ext/elasticsearch.py` initializes `Elasticsearch` using `ELASTICSEARCH_HOSTS` and `ELASTICSEARCH_CONFIG`.
- Index lifecycle + core search:
  - `kadi/lib/search/core.py` defines `BaseMapping`, `create_index`, `add_to_index`, `remove_from_index`, and `search_index`.
  - Index naming: `<tablename>_<timestamp>`, with an alias `<tablename>` that points to the current index.
  - `search_index` uses `Search(...).source(False)` (only metadata/hits returned) and supports `query`, `sort`, `filter_ids`, pagination.
  - `ELASTICSEARCH_ENABLE_FALLBACK` controls whether ES connection failures raise or fall back.
- CLI utilities: `kadi/cli/commands/search.py`
  - `kadi search init` creates indices for all searchable models.
  - `kadi search reindex --i-am-sure` rebuilds indices and swaps aliases.
  - `kadi search ls` lists indices/aliases.
  - `kadi search remove <index> --i-am-sure` deletes indices.

## Backend: searchable models + mappings
- Searchable models use `SearchableMixin` (`kadi/lib/search/models.py`) and set `Meta.search_mapping`:
  - Records: `kadi/modules/records/models.py` -> `kadi.modules.records.mappings.RecordMapping`
  - Collections: `kadi/modules/collections/models.py` -> `kadi.modules.collections.mappings.CollectionMapping`
  - Groups: `kadi/modules/groups/models.py` -> `kadi.modules.groups.mappings.GroupMapping`
  - Templates: `kadi/modules/templates/models.py` -> `kadi.modules.templates.mappings.TemplateMapping`
- Listener wiring: `kadi/app.py` calls `SearchableMixin.register_search_listeners()` when `ELASTICSEARCH_HOSTS` is configured.
- Shared mapping base:
  - `kadi/lib/resources/mappings.py` defines `ResourceMapping` (identifier/title/plain_description/created_at/last_modified).
  - Uses `TRIGRAM_ANALYZER` from `kadi/lib/search/core.py` (ngram 3/3 + lowercase) for `identifier` and `title`.
- Record-specific mapping for extra metadata:
  - `kadi/modules/records/mappings.py` defines `RecordMapping` with nested `extras_*` fields (`extras_str`, `extras_int`, `extras_float`, `extras_bool`, `extras_date`).
  - `_flatten_extras` flattens nested extras into dotted keys (or numeric indices for lists) before indexing.

## Backend: search query building
- Core resource search: `kadi/lib/resources/utils.py::search_resources`
  - Builds an ES query with `elasticsearch.dsl.Q` based on the search query:
    - Quoted query -> `multi_match` phrase query across `identifier.text`, `title.text`, `plain_description`.
    - Short query (<3) -> `phrase_prefix` over identifier/title + `match_phrase` on description.
    - Otherwise -> `multi_match` (boosted) + fuzzy `multi_match` (lower weight) combined with `bool should`.
  - Sorting:
    - `_score` becomes `['_score', '-last_modified']`.
    - For `title`/`identifier` sorts, uses `.keyword` field.
  - Accepts `extra_es_query` to `must`-combine with the base query.
  - On ES connection failure (and fallback enabled), falls back to SQL query with `filter_ids` and `last_modified` desc.
- Records search with extra metadata filters: `kadi/modules/records/utils.py::search_records`
  - Builds a SQL query for permissions/visibility/tags/collections/mimetype filters and extracts `record_ids`.
  - Builds `extra_es_query` via `_extras_dict_to_query`, which:
    - Supports keys, strings, numeric ranges (int/float), booleans, and date ranges.
    - Creates nested queries for each extra type and combines multiple queries as `(Q1 AND Q2) OR (Q3 AND Q4)` based on `link` operators.
    - Uses quoted string/key for exact matches and fuzzy/prefix matches otherwise.
  - Calls `search_resources` with `filter_ids=record_ids` and `extra_es_query`.

## API endpoints that expose search
- Resource search endpoints:
  - Records: `kadi/modules/records/api/public/get.py` -> `GET /records`
    - Query params: `query`, `extras` (JSON array), `sort`, `visibility`, `explicit_permissions`, `user`, `collection`, `child_collections`, `type`, `tag`, `tag_operator`, `mimetype`, `instance`.
    - `instance` triggers a federated request to an external Kadi4Mat instance.
  - Collections: `kadi/modules/collections/api/public/get.py` -> `GET /collections`
  - Groups: `kadi/modules/groups/api/public/get.py` -> `GET /groups`
  - Templates: `kadi/modules/templates/api/public/get.py` -> `GET /templates`
- Quick search endpoint (navbar): `kadi/modules/main/api/internal/get.py` -> `GET /quick-search`
  - SQL `ILIKE` on title/identifier, plus ID match when query is numeric.
  - Unions all resource types, sorted by last_modified, limit 5.
- Saved searches:
  - Model: `kadi/lib/search/models.py::SavedSearch` (stores `object` and `query_string`).
  - Schema: `kadi/lib/search/schemas.py::SavedSearchSchema` (builds edit/remove/view links).
  - API: `kadi/modules/main/api/internal/{get,post,patch,delete}.py` for CRUD.

## Frontend search UI
- Search components: `kadi/assets/scripts/components/global/search/`
  - `SearchForm.vue` controls query/sort/extras and syncs URL params.
  - `SearchExtras.vue` builds the JSON `extras` query payload for record extra metadata search.
  - `SearchResults.vue` reads `window.location.search` and calls the appropriate API endpoint; supports pagination and federated search errors.
  - `SearchFilter.vue`, `SearchSelection.vue`, `SearchToggle.vue`, `SearchPerPage.vue`, `SearchInstances.vue` handle auxiliary filter/selection UI.
- Quick search UI:
  - Component: `kadi/assets/scripts/components/lib/base/QuickSearch.vue` (debounced search, dropdown results).
  - Mounted in `kadi/assets/scripts/app/main.js` under `#base-quick-search`.

## Tests and fixtures covering search
- ES fixture and mocking: `tests/fixtures/core.py` patches `kadi.lib.search.core.es` for predictable results.
- Mapping tests: `tests/modules/*/test_mappings.py` (records, collections, groups, templates).
- Saved search API tests: `tests/modules/main/test_api.py`.

## Notes for extending search
- If you add new searchable resource types, implement a mapping class, set `Meta.search_mapping`, and ensure `SearchableMixin` is inherited.
- For record extra metadata, keep the `extras` query format in sync with `SearchExtras.vue` and `_extras_dict_to_query`.
- Consider how `ELASTICSEARCH_ENABLE_FALLBACK` should behave for new endpoints (fallback SQL vs. hard errors).
