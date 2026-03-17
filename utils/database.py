"""
Database utilities for Cemetery Manager

Helper functions for database operations.
"""

import os


class DatabaseManager:
    """Manages database connections and layer access."""
    
    def __init__(self):
        self.gpkg_path = None
        self.layers = {}
        
    def set_path(self, path: str):
        """Set the GeoPackage path."""
        self.gpkg_path = path
        self.layers = {}
        
    def get_layer(self, name: str):
        """Get a layer by name from the GeoPackage."""
        if name in self.layers:
            return self.layers[name]
            
        if not self.gpkg_path:
            return None
            
        uri = f"{self.gpkg_path}|layername={name}"
        from qgis.core import QgisVectorLayer
        layer = QgisVectorLayer(uri, name, "ogr")
        
        if layer.isValid():
            self.layers[name] = layer
            return layer
            
        return None
        
    def get_all_layers(self):
        """Get all cemetery management layers."""
        layer_names = ['Cemeteries', 'Sections', 'Blocks', 'Lots', 'Gravesites', 'Owners', 'Burials']
        
        layers = {}
        for name in layer_names:
            layer = self.get_layer(name)
            if layer:
                layers[name] = layer
                
        return layers
