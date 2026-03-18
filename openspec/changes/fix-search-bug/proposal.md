## Why

The search functionality in the Search tab has two bugs: (1) when the search text field is empty, it returns ALL records instead of none, and (2) when there is text in the search field, it returns no results. This makes the search unusable for finding cemetery records.

## What Changes

- Fix search to return empty results when search field is blank
- Fix search text matching to properly find records
- Add debug logging to help diagnose field name mismatches
- Handle case where configured search fields don't exist in the layer

## Capabilities

### New Capabilities

- `search-functionality`: Fix the search/filter logic in SearchService to correctly return results when text is provided and return nothing when search is empty

### Modified Capabilities

- (none - bug fix only)

## Impact

- **Files Modified**: `services/search_service.py` - the `_filter_features` and `_search_by_text` methods
- **Dependencies**: No new dependencies