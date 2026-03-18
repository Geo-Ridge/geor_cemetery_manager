## Context

The SearchService in `services/search_service.py` has two bugs:
1. **Empty search returns all**: Line 139 in `_filter_features` returns all features when `search_text` is empty
2. **Text search returns nothing**: The `_search_by_text` method at line 146-163 may not find matches due to field name mismatches or logic issues

Current code flow:
```python
def _filter_features(...):
    if search_text:                          # Line 136
        features = self._search_by_text(...) # Line 137
    else:
        features = list(layer.getFeatures()) # Line 139 - returns ALL when empty!
```

## Goals / Non-Goals

**Goals:**
- Fix empty search to return no results instead of all records
- Fix text search to actually find matching records
- Add fallback field detection when configured fields don't exist

**Non-Goals:**
- Adding new search features or filters
- Changing the search UI

## Decisions

### 1. Empty Search Behavior

**Decision**: Return empty list when search text is empty (or only whitespace).

**Rationale**: Users should explicitly search for something. Returning all records is unexpected and slow with large datasets.

### 2. Field Matching Fallback

**Decision**: If configured search fields don't exist, fall back to checking ALL text fields in the layer.

**Rationale**: The current fallback uses only the first 2 fields which may not be the right ones. A better approach is to try ALL fields that look like text (not geometry, not ID fields).

### 3. Search Matching Logic

**Decision**: Use case-insensitive substring matching on all text fields.

**Rationale**: Users shouldn't need to match exact case or full field value. Substring match is more user-friendly.

## Risks / Trade-offs

- **[Risk]** Performance with many fields → **Mitigation**: Only check fields that are string type
- **[Risk]** Field name variations in different databases → **Mitigation**: Try multiple common field name patterns (FirstName, first_name, First_Name)

## Migration Plan

1. Modify `_filter_features` to return empty when search text is empty/blank
2. Improve `_search_by_text` to handle missing fields gracefully
3. Add fallback to search all text fields if configured fields not found
4. Test with actual database to verify fix works