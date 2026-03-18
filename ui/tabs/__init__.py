"""
Tab widgets for the cemetery manager dock.

Each tab handles a specific functional area with single responsibility.
"""

from .search_tab import SearchTab
from .reports_tab import ReportsTab
from .import_tab import ImportTab

__all__ = [
    'SearchTab',
    'ReportsTab',
    'ImportTab',
]