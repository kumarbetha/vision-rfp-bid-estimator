# Architecture Notes

- **Taxonomy Prompt Caching:** `load_cached_taxonomy()` uses `@lru_cache` so the NRM3-style equipment catalog is loaded once and referenced as a compact digest instead of being duplicated on every vision request.
- **Constrained Equipment Codes:** Any code not present in the catalog is placed in `rejected_codes` and excluded from bid totals.
- **Internal vs Client Cost Isolation:** `internal_breakdown` (unit costs and gross margin) is omitted unless `include_internal_costs=True` is explicitly requested by an internal pricing caller.
