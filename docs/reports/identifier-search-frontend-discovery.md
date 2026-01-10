# Frontend Search UI Discovery (Identifier-Only Field)

This report documents the frontend search UI flow in Kadi4Mat and the specific areas to touch when adding an identifier-only search field. It focuses on the "search sections" on records/collections/groups/templates pages and the shared search components they use.

## Where search UI is rendered
Search sections are built from a shared Vue component and page-specific templates:
- `kadi/modules/records/templates/records/records.html`
- `kadi/modules/collections/templates/collections/collections.html`
- `kadi/modules/groups/templates/groups/groups.html`
- `kadi/modules/templates/templates/templates/templates.html`

Each page mounts `<search-form>` and `<search-results>`, with additional filters (via `<search-filter>`, `<search-selection>`, `<search-toggle>`) in the left sidebar. Records additionally enable extra-metadata search via `:extras-search="true"`.

## Core search components and conventions

### SearchForm (primary search fields)
- File: `kadi/assets/scripts/components/global/search/SearchForm.vue`
- Responsible for the main text query (param `query`), sort controls (`sort`), and record extras (`extras` JSON param).
- Uses URL search parameters as the source of truth:
  - `kadi.utils.getSearchParam` reads existing query params on load.
  - `kadi.utils.setSearchParam` + `replaceState` update the URL when inputs change.
- Emits `search` only when relevant state changes (`query`, `extras`, `extrasSearchActive`).
- Conventions worth matching:
  - `clear-button` in the input group for easy clearing.
  - `@keydown.enter="search"` to run without clicking the button.
  - Tracks `prev*` values to avoid unnecessary searches.

### SearchResults (request layer)
- File: `kadi/assets/scripts/components/global/search/SearchResults.vue`
- Reads the full URL query string (`window.location.search`) and builds request params using `URLSearchParams.getAll`.
- Sends `axios.get(this.endpoint, {params})` to the backend API.
- This means **any new param added to the URL** (e.g., `identifier_contains`) is automatically sent to the API without modifying SearchResults.

### Filters and toggles
- `SearchFilter.vue`: multi-value token filter with optional dynamic selection. Adds multiple values for a param via URL search params.
- `SearchSelection.vue`: single select dropdown tied to one param.
- `SearchToggle.vue`: boolean toggle (writes `param=true` to URL).

These components all follow the same pattern: mutate URL params and emit `search`.

## Saved searches
- File: `kadi/assets/scripts/components/global/search/SavedSearch.vue`
- Saved searches store the current URL query string (minus ignored params like `page`).
- Any new search param introduced in the URL will be persisted automatically in saved searches.

## Supporting utilities
- URL query helpers in `kadi/assets/scripts/lib/utils.js`:
  - `getSearchParam`, `hasSearchParam`, `setSearchParam`, `removeSearchParam`, `replaceState`.

## Implications for an identifier-only field
- The natural place to add an identifier-only input is `SearchForm.vue` because:
  - It already manages the primary search inputs and URL sync.
  - It uses a single-value input pattern rather than multi-value tokens.
- Adding a new input that writes `identifier_contains` into the URL will automatically:
  - Trigger `SearchResults.vue` to include it in requests.
  - Include it in saved searches.
  - Follow existing patterns for search form fields (input group, clear button, enter-to-search).

## Files likely to change when implementing
- `kadi/assets/scripts/components/global/search/SearchForm.vue`
  - Add field state and URL param handling for `identifier_contains`.
  - Update the search-change guard to include the new field.
- Templates may remain unchanged (they already include `<search-form>`).
- i18n strings: add a new placeholder label for the identifier-only field.
