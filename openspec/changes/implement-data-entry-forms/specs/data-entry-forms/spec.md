## ADDED Requirements

### Requirement: Dock toolbar displays data entry actions
The system SHALL display all data entry actions in a toolbar at the top of the dock widget, replacing the Data Entry tab.

#### Scenario: Toolbar visible on dock open
- **WHEN** user opens the Cemetery Manager dock
- **THEN** toolbar with icon buttons is visible at top of dock

#### Scenario: Toolbar buttons present
- **WHEN** toolbar is displayed
- **THEN** buttons for: Add Cemetery, Add Section, Add Block, Add Lot, Add Gravesite, Add Owner, Add Burial, Digitize

### Requirement: User can add Cemetery via form dialog
The system SHALL allow users to create a new Cemetery by clicking the toolbar "Add Cemetery" button, which opens a form dialog with Name, Description, Address, and Total Acres fields.

#### Scenario: Open cemetery form
- **WHEN** user clicks "Add Cemetery" button in toolbar
- **THEN** CemeteryFormDialog opens with empty fields

#### Scenario: Create cemetery with valid data
- **WHEN** user fills in Name (required), then clicks Save
- **THEN** new cemetery record is created in the database and dialog closes

#### Scenario: Create cemetery with missing required field
- **WHEN** user leaves Name empty and clicks Save
- **THEN** validation error message appears, form remains open

### Requirement: User can add Section via form dialog
The system SHALL allow users to create a new Section by clicking toolbar "Add Section" button, which opens a form with Name and Cemetery ID fields.

#### Scenario: Open section form
- **WHEN** user clicks "Add Section" button in toolbar
- **THEN** SectionFormDialog opens

### Requirement: User can add Block via form dialog
The system SHALL allow users to create a new Block by clicking toolbar "Add Block" button.

#### Scenario: Open block form
- **WHEN** user clicks "Add Block" button in toolbar
- **THEN** BlockFormDialog opens

### Requirement: User can add Lot via form dialog
The system SHALL allow users to create a new Lot by clicking toolbar "Add Lot" button.

#### Scenario: Open lot form
- **WHEN** user clicks "Add Lot" button in toolbar
- **THEN** LotFormDialog opens

### Requirement: User can add Gravesite via form dialog
The system SHALL allow users to create a new Gravesite by clicking toolbar "Add Gravesite" button.

#### Scenario: Open gravesite form
- **WHEN** user clicks "Add Gravesite" button in toolbar
- **THEN** GravesiteFormDialog opens

### Requirement: User can add Owner via form dialog
The system SHALL allow users to create a new Owner by clicking toolbar "Add Owner" button.

#### Scenario: Open owner form
- **WHEN** user clicks "Add Owner" button in toolbar
- **THEN** OwnerFormDialog opens

### Requirement: User can add Burial via form dialog
The system SHALL allow users to create a new Burial by clicking toolbar "Add Burial" button.

#### Scenario: Open burial form
- **WHEN** user clicks "Add Burial" button in toolbar
- **THEN** BurialFormDialog opens