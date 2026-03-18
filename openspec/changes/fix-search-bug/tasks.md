## 1. Fix Empty Search Behavior

- [ ] 1.1 Modify `_filter_features` in search_service.py to return empty list when search_text is empty or whitespace only

## 2. Fix Text Search Matching

- [ ] 2.1 Update `_search_by_text` to handle field name variations (FirstName vs first_name vs First_Name)
- [ ] 2.2 Add fallback to search all text fields when configured fields don't exist
- [ ] 2.3 Ensure case-insensitive substring matching works correctly

## 3. Test

- [ ] 3.1 Test empty search returns no results
- [ ] 3.2 Test search with text finds matching records
- [ ] 3.3 Test search works with different field name formats
- [ ] 3.4 Test case-insensitive matching