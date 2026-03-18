## 1. Restructure Dock Toolbar

- [ ] 1.1 Add QToolBar to dock.py with action buttons for all entity types
- [ ] 1.2 Use Qt standard icons (SP_FileDialogNewFolder, etc.)
- [ ] 1.3 Add separators between entity groups
- [ ] 1.4 Remove Data Entry tab from tab widget creation
- [ ] 1.5 Keep Search, Reports, Import tabs (3 tabs total)

## 2. Wire Toolbar Actions to Forms

- [ ] 2.1 Add import statements for all 7 form dialogs in dock.py
- [ ] 2.2 Add handler for Add Cemetery action → opens CemeteryFormDialog
- [ ] 2.3 Add handler for Add Section action → opens SectionFormDialog
- [ ] 2.4 Add handler for Add Block action → opens BlockFormDialog
- [ ] 2.5 Add handler for Add Lot action → opens LotFormDialog
- [ ] 2.6 Add handler for Add Gravesite action → opens GravesiteFormDialog
- [ ] 2.7 Add handler for Add Owner action → opens OwnerFormDialog
- [ ] 2.8 Add handler for Add Burial action → opens BurialFormDialog

## 3. Wire Digitize Tool

- [ ] 3.1 Add import for GravesiteDigitizeTool from utils.digitize_tool
- [ ] 3.2 Add handler for Digitize action → create tool and activate on canvas
- [ ] 3.3 Pass gravesites layer to digitize tool
- [ ] 3.4 Handle case when no gravesites layer loaded (show warning)

## 4. Cleanup

- [ ] 4.1 Remove or repurpose ui/tabs/data_entry_tab.py
- [ ] 4.2 Update ui/tabs/__init__.py to remove DataEntryTab export

## 5. Test

- [ ] 5.1 Test toolbar buttons open correct form dialogs
- [ ] 5.2 Test forms can create new records
- [ ] 5.3 Test digitize tool activates on map canvas
- [ ] 5.4 Test digitize tool Escape key cancels