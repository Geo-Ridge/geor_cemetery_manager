"""
Data access repository for cemetery layers.

Provides a clean abstraction over QGIS vector layers with:
- Lazy loading of layers
- Caching of loaded layers
- Settings persistence
- Type-safe feature access
"""

import os
from typing import Optional, List, Dict, Any, Iterator

from .entities import EntityType


def get_feature_value(feature: Any, field: str, default: str = "") -> Any:
    """
    Safely extract a value from a QGIS feature.
    
    Args:
        feature: QGIS feature object
        field: Field name to extract
        default: Default value if field doesn't exist or error occurs
    
    Returns:
        The field value or default
    """
    try:
        return feature[field]
    except (KeyError, RuntimeError):
        return default


class LayerRepository:
    """
    Manages access to GeoPackage layers.
    
    Responsibilities:
    - Load and cache vector layers from GeoPackage
    - Provide settings persistence for database path
    - Expose clean API for layer operations
    
    Single Responsibility: Data access to cemetery layers.
    """
    
    LAYER_NAMES = [
        EntityType.CEMETERIES,
        EntityType.SECTIONS,
        EntityType.BLOCKS,
        EntityType.LOTS,
        EntityType.GRAVESITES,
        EntityType.OWNERS,
        EntityType.BURIALS,
    ]
    
    def __init__(self) -> None:
        """Initialize repository with no database loaded."""
        self._gpkg_path: Optional[str] = None
        self._layers: Dict[str, Any] = {}
    
    @property
    def gpkg_path(self) -> Optional[str]:
        """Get current GeoPackage path."""
        return self._gpkg_path
    
    @property
    def is_loaded(self) -> bool:
        """Check if database is loaded."""
        return self._gpkg_path is not None and bool(self._layers)
    
    def set_database_path(self, path: str) -> None:
        """
        Set database path and clear cached layers.
        
        Args:
            path: Path to GeoPackage file
        """
        self._gpkg_path = path
        self._layers = {}
    
    def get_layer(self, name: str) -> Optional[Any]:
        """
        Get a layer by name, loading it if necessary.
        
        Args:
            name: Layer name (e.g., 'Cemeteries', 'Sections')
        
        Returns:
            QGIS vector layer or None if not found/invalid
        """
        if name in self._layers:
            return self._layers[name]
        
        if not self._gpkg_path:
            return None
        
        layer = self._load_layer(name)
        if layer and layer.isValid():
            self._layers[name] = layer
            return layer
        
        return None
    
    def get_all_layers(self) -> Dict[str, Any]:
        """
        Get all loaded layers.
        
        Returns:
            Dictionary mapping layer names to QGIS vector layers
        """
        for name in self.LAYER_NAMES:
            if name not in self._layers:
                self.get_layer(name)
        
        return {k: v for k, v in self._layers.items() if v and v.isValid()}
    
    def get_loaded_layer_names(self) -> List[str]:
        """Get list of successfully loaded layer names."""
        return list(self.get_all_layers().keys())
    
    def reload_layers(self) -> List[str]:
        """Force reload of all layers. Returns list of loaded layer names."""
        self._layers = {}
        return self.get_loaded_layer_names()
    
    def load_settings(self, settings_path: str) -> Optional[str]:
        """
        Load database path from settings file.
        
        Args:
            settings_path: Path to settings file
        
        Returns:
            Database path if exists, None otherwise
        """
        if os.path.exists(settings_path):
            with open(settings_path, 'r', encoding='utf-8') as f:
                path = f.read().strip()
                if path and os.path.exists(path):
                    return path
        return None
    
    def save_settings(self, settings_path: str, database_path: str) -> None:
        """
        Save database path to settings file.
        
        Args:
            settings_path: Path to settings file
            database_path: Path to GeoPackage database
        """
        with open(settings_path, 'w', encoding='utf-8') as f:
            f.write(database_path)
    
    def get_settings_path(self, plugin_dir: str) -> str:
        """Get path to settings file in plugin directory."""
        return os.path.join(plugin_dir, 'settings.txt')
    
    def _load_layer(self, name: str) -> Optional[Any]:
        """Load a single layer from GeoPackage."""
        if not self._gpkg_path:
            return None
        
        uri = f"{self._gpkg_path}|layername={name}"
        vector_layer = self._create_vector_layer(uri, name)
        return vector_layer
    
    def _create_vector_layer(self, uri: str, name: str) -> Optional[Any]:
        """Create QGIS vector layer safely."""
        try:
            import importlib
            qgis_core = importlib.import_module('qgis.core')
            vector_class = getattr(qgis_core, 'QgsVectorLayer', None)
            if vector_class:
                return vector_class(uri, name, "ogr")
        except Exception:
            pass
        return None


class FeatureIterator:
    """
    Iterator for QGIS features with safe access.
    
    Provides a clean interface for iterating over features
    with consistent error handling.
    """
    
    def __init__(self, layer: Any) -> None:
        """Initialize with a QGIS vector layer."""
        self._layer = layer
    
    def __iter__(self) -> Iterator[Any]:
        """Iterate over all features in the layer."""
        if self._layer:
            return iter(self._layer.getFeatures())
        return iter([])
    
    def filter(self, field: str, value: Any) -> List[Any]:
        """
        Filter features by field value.
        
        Args:
            field: Field name to filter by
            value: Value to match
        
        Returns:
            List of matching features
        """
        results = []
        for feature in self:
            if get_feature_value(feature, field) == value:
                results.append(feature)
        return results
    
    def search(self, fields: List[str], text: str, case_sensitive: bool = False) -> List[Any]:
        """
        Search features by text in specified fields.
        
        Args:
            fields: Field names to search in
            text: Search text
            case_sensitive: Whether to match case
        
        Returns:
            List of matching features
        """
        search_text = text if case_sensitive else text.lower()
        results = []
        
        for feature in self:
            for field in fields:
                value = get_feature_value(feature, field)
                if value:
                    check_value = value if case_sensitive else str(value).lower()
                    if search_value in check_value:
                        results.append(feature)
                        break
        
        return results