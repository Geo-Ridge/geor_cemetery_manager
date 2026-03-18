"""
Layer service for managing database connections and layer loading.

Responsibility: Orchestrate layer operations using core repository.
Single Responsibility: Coordinate layer access, delegates to core.repository.
"""

from typing import Optional, List, Dict, Any

from core.repository import LayerRepository
from core.entities import EntityType


class LayerService:
    """
    Service for managing GeoPackage layers.
    
    Wraps core.repository.LayerRepository to provide a clean service interface
    for the UI layer.
    
    Responsibilities:
    - Provide service-level API for layer operations
    - Load/save settings
    - Coordinate with core repository
    
    Single Reason to Change: Layer loading strategy changes.
    """
    
    def __init__(self) -> None:
        """Initialize the layer service with a repository."""
        self._repository = LayerRepository()
    
    @property
    def gpkg_path(self) -> Optional[str]:
        """Get current GeoPackage path."""
        return self._repository.gpkg_path
    
    def set_database_path(self, path: str) -> None:
        """Set database path and clear cached layers."""
        self._repository.set_database_path(path)
    
    def get_layer(self, name: str) -> Optional[Any]:
        """Get layer by name."""
        return self._repository.get_layer(name)
    
    def get_all_layers(self) -> Dict[str, Any]:
        """Get all loaded layers."""
        return self._repository.get_all_layers()
    
    def load_layers(self) -> List[str]:
        """Load all valid layers from GeoPackage."""
        return self._repository.reload_layers()
    
    def load_settings(self, settings_path: str) -> Optional[str]:
        """Load database path from settings file."""
        return self._repository.load_settings(settings_path)
    
    def save_settings(self, settings_path: str, database_path: str) -> None:
        """Save database path to settings file."""
        self._repository.save_settings(settings_path, database_path)
    
    def get_settings_path(self, plugin_dir: str) -> str:
        """Get path to settings file in plugin directory."""
        return self._repository.get_settings_path(plugin_dir)