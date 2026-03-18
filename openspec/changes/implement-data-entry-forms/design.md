## Context

Current dock layout has a Data Entry tab with plain push buttons that don't look like QGIS tools. The tab is redundant - actions can live in the main toolbar for better UX. Form dialogs exist in `ui/dialogs/` and GravesiteDigitizeTool in `utils/digitize_tool.py`.

**Proposed layout:**
```
┌─────────────────────────────────────────────────┐
│ [☰] [🏛️] [📐] [▢] [📍] [sep] [👤] [⚰️] [📍Dig]│  ← new toolbar
├─────────────────────────────────────────────────┤
│ [Search] [Reports] [Import]                     │  ← 3 tabs (Data Entry removed)
├─────────────────────────────────────────────────┤
│ Cemetery: [▼] Section: [▼] Block: [▼] Lot: [▼] │  ← hierarchy stays
└─────────────────────────────────────────────────┘
```

## Goals / Non-Goals

**Goals:**
- Add QToolBar to dock with icon buttons for all entity creation actions
- Remove Data Entry tab (cleaner 3-tab layout)
- Wire toolbar buttons to open correct form dialogs
- Wire digitize button to activate GravesiteDigitizeTool

**Non-Goals:**
- Modifying form dialogs (they're already implemented)
- Creating custom icons (use Qt standard icons)
- Changing hierarchy selector

## Decisions

### 1. Toolbar vs Tab Buttons

**Decision**: Use QToolBar in dock, remove Data Entry tab.

**Rationale**: Actions visible at all times without tab switching. Matches QGIS toolbar paradigm.

**Alternative**: Keep tab, add toolbar inside tab - more complex, less visible.

### 2. Icon Source

**Decision**: Use Qt's built-in icons via `QStyle.SP_*` constants.

**Rationale**: No external assets needed, matches Qt/QGIS look.

### 3. Form Dialog Instantiation

**Decision**: Create forms in `_create_toolbar()` method, pass `layer_service` to get layers when opened.

**Rationale**: Keep dock as orchestrator, forms created on-demand when button clicked.

### 4. Digitize Tool Integration

**Decision**: Create GravesiteDigitizeTool instance on button click, pass canvas from `iface.mapCanvas()`.

**Rationale**: Map tools require active canvas; creating on-demand ensures valid context.

## Risks / Trade-offs

- **[Risk]** Toolbar gets too crowded → **Mitigation**: Use separators between groups, keep labels short
- **[Risk]** Form dialogs field mismatch with layer → **Mitigation**: Forms handle gracefully, show blank fields
- **[Risk]** Digitize without loaded layer → **Mitigation**: Check layer exists, show warning if not

## Migration Plan

1. Modify `dock.py` to add action buttons to toolbar (remove Data Entry tab creation)
2. Add form dialog imports to dock.py
3. Wire each toolbar button to open corresponding form dialog
4. Wire digitize button to create and activate GravesiteDigitizeTool
5. Remove or repurpose `ui/tabs/data_entry_tab.py`
6. Test all toolbar buttons open correct forms
7. Test digitize tool activates on map