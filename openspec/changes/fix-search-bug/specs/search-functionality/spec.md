## ADDED Requirements

### Requirement: Empty search returns no results
When the user enters no search text (or only whitespace), the search SHALL return an empty list of results instead of all records.

#### Scenario: Empty search field
- **WHEN** user clears the search text field and clicks Search
- **THEN** system displays "No results found" message (empty result list)

#### Scenario: Whitespace-only search
- **WHEN** user enters only spaces in search field and clicks Search
- **THEN** system returns empty result list

### Requirement: Text search finds matching records
When the user enters search text, the system SHALL find records where any text field contains the search text as a case-insensitive substring.

#### Scenario: Search by first name
- **WHEN** user enters "John" in search field and clicks Search
- **THEN** system returns all records where FirstName contains "john" (case-insensitive)

#### Scenario: Search by last name
- **WHEN** user enters "Smith" in search field and clicks Search
- **THEN** system returns all records where LastName contains "smith"

#### Scenario: Search matches substring
- **WHEN** user enters "Jo" in search field
- **THEN** system returns records with "John", "Joanna", "Joey" in name fields

#### Scenario: Search with mixed case
- **WHEN** user enters "JOHN" in search field
- **THEN** system returns records with "John", "john", "JOHN"

### Requirement: Search works when configured fields don't exist
If the search configuration specifies field names that don't exist in the layer, the system SHALL fall back to searching all available text fields.

#### Scenario: Unknown field configuration
- **WHEN** search is configured for 'FirstName' but layer has 'first_name'
- **THEN** system falls back to searching all text fields in the layer