"""
Dialogs package - re-exports from ui.dialogs for backward compatibility.
"""

from .ui.dialogs.cemetery_form import CemeteryFormDialog
from .ui.dialogs.section_form import SectionFormDialog
from .ui.dialogs.block_form import BlockFormDialog
from .ui.dialogs.lot_form import LotFormDialog
from .ui.dialogs.gravesite_form import GravesiteFormDialog
from .ui.dialogs.owner_form import OwnerFormDialog
from .ui.dialogs.burial_form import BurialFormDialog

__all__ = [
    'CemeteryFormDialog',
    'SectionFormDialog',
    'BlockFormDialog',
    'LotFormDialog',
    'GravesiteFormDialog',
    'OwnerFormDialog',
    'BurialFormDialog',
]