## Why

The Data Entry tab uses basic push buttons in horizontal layouts that look out of place in QGIS. More importantly, the actions (Add Cemetery, Add Gravesite, etc.) are hidden inside a tab instead of being easily accessible. The actual form dialogs exist in `ui/dialogs/` and the digitize tool exists in `utils/digitize_tool.py` - they're implemented but not connected.

## What Changes

**UI Restructuring:**
- Remove Data Entry tab (3 tabs instead of 4)
- Move all entity creation actions to dock toolbar with QToolBar and standard icons
- Toolbar buttons use Qt icon set (no custom icons needed)
- Each toolbar button opens corresponding form dialog

**Actions in Toolbar:**
- Add Cemetery (icon: `SP_FileDialogNewFolder` or similar)
- Add Section
- Add Block
- Add Lot
- Add Gravesite
- Add Owner
- Add Burial
- Digitize Gravesite (activates map tool)

**Form Wiring:**
- Connect each toolbar button to open appropriate form dialog with correct layer
- Connect Digitize button to activate GravesiteDigitizeTool
- Pass QGIS iface to enable map canvas access for digitize tool

## Capabilities

### New Capabilities

- `toolbar-data-entry`: Move data entry actions to dock toolbar with icons for cleaner UX
- `data-entry-forms`: Connect toolbar buttons to form dialogs for creating cemetery entities
- `gravesite-digitize`: Connect digitize button to the existing GravesiteDigitizeTool

### Modified Capabilities

- `ui-structure`: Change from 4-tab layout to 3-tab layout with toolbar actions

## Impact

- **Files Modified**: 
  - `dock.py` - add QToolBar with action buttons
  - `ui/tabs/data_entry_tab.py` - can remove or repurpose
- **Files Used**: `ui/dialogs/*.py` (7 form dialogs), `utils/digitize_tool.py` (GravesiteDigitizeTool)
- **Dependencies**: No new dependencies