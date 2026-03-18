## ADDED Requirements

### Requirement: User can digitize gravesite on map
The system SHALL allow users to draw a new gravesite on the map canvas by clicking "Digitize Gravesite" button, which activates the GravesiteDigitizeTool for point placement.

#### Scenario: Activate digitize tool with valid layer
- **WHEN** user clicks "Digitize Gravesite" button and gravesites layer is loaded
- **THEN** GravesiteDigitizeTool activates with cross cursor

#### Scenario: Click on canvas creates point
- **WHEN** digitize tool is active and user clicks on map
- **THEN** a point geometry is created at click location and signal emitted

#### Scenario: Cancel digitizing with Escape
- **WHEN** digitize tool is active and user presses Escape
- **THEN** tool is deactivated and cursor returns to default

#### Scenario: Digitize without loaded layer
- **WHEN** user clicks "Digitize Gravesite" button but no gravesites layer is loaded
- **THEN** warning message appears indicating layer required