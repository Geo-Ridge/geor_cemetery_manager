"""
Digitizing Map Tool

Custom QGIS map tool for guided gravesite digitizing.
"""

from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.PyQt.QtWidgets import QMessageBox


def get_digitize_tool_class():
    """Get the map tool class, handling QGIS version differences."""
    MapToolClass = None
    try:
        from qgis.gui import QgSMapTool
        if QgSMapTool is not None:
            return QgSMapTool
    except:
        pass
    try:
        from qgis.gui import QCanvasItemSource
        return QCanvasItemSource
    except:
        pass
    return None


def get_geometry_classes():
    """Get geometry classes, handling QGIS version differences."""
    PointClass = None
    GeometryClass = None
    try:
        from qgis.core import QgSPoint
        from qgis.core import QgSGeometry
        if QgSPoint is not None and QgSGeometry is not None:
            PointClass = QgSPoint
            GeometryClass = QgSGeometry
    except:
        pass
    return PointClass, GeometryClass


def make_digitize_tool(canvas, dock_widget):
    """Factory function to create the digitize tool."""
    MapToolClass = get_digitize_tool_class()
    QgSPoint, QgSGeometry = get_geometry_classes()
    
    if MapToolClass is None:
        raise ImportError("No map tool class available")
    if QgSPoint is None or QgSGeometry is None:
        raise ImportError("No geometry class available")
    
    class GravesiteDigitizeTool(MapToolClass):
        gravesite_digitized = pyqtSignal(object)
        
        def __init__(self, canvas_inner, dock_widget_inner):
            super().__init__(canvas_inner)
            self.canvas = canvas_inner
            self.dock_widget = dock_widget_inner
            self.layer = None
            self.current_lot_id = None
            self.vertex_marker = None
            self.setCursor(Qt.CrossCursor)
            
        def activate(self):
            super().activate()
            self.canvas.setCursor(Qt.CrossCursor)
            print("Cemetery Manager: Click on map to place gravesite. Press Escape to cancel.")
            
        def deactivate(self):
            if self.vertex_marker:
                self.canvas.scene().removeItem(self.vertex_marker)
                self.vertex_marker = None
            super().deactivate()
            
        def set_layer(self, layer):
            self.layer = layer
            
        def set_current_lot(self, lot_id):
            self.current_lot_id = lot_id
            
        def canvasReleaseEvent(self, event):
            if event.button() != Qt.LeftButton:
                return
            if not self.layer:
                QMessageBox.warning(self.canvas, "No Layer", "Please select a gravesite layer first.")
                return
            if not self.current_lot_id:
                QMessageBox.warning(self.canvas, "No Lot Selected", "Please select a Lot first.")
                return
            try:
                point = self.toMapCoordinates(event.pos())
                if point:
                    self._digitize_at_point(point)
            except Exception as e:
                QMessageBox.critical(self.canvas, "Error", f"Failed to digitize: {str(e)}")
                
        def keyPressEvent(self, event):
            if event.key() == Qt.Key_Escape:
                self._cancel_digitizing()
                event.accept()
            else:
                super().keyPressEvent(event)
                
        def _digitize_at_point(self, point):
            try:
                if isinstance(point, tuple):
                    geometry = QgSGeometry.fromPoint(QgSPoint(point[0], point[1]))
                else:
                    geometry = QgSGeometry.fromPoint(point)
                self.gravesite_digitized.emit(geometry)
            except Exception as e:
                print(f"Cemetery Manager Error: {str(e)}")
                QMessageBox.critical(self.canvas, "Error", f"Failed to digitize: {str(e)}")
                
        def _cancel_digitizing(self):
            if self.vertex_marker:
                self.canvas.scene().removeItem(self.vertex_marker)
                self.vertex_marker = None
            print("Cemetery Manager: Digitizing cancelled")
            self.canvas.unsetMapTool(self)
    
    return GravesiteDigitizeTool(canvas, dock_widget)
    """Custom map tool for digitizing gravesites."""
    
    gravesite_digitized = pyqtSignal(object)
    
    def __init__(self, canvas, dock_widget):
        """Initialize the digitizing tool."""
        super().__init__(canvas)
        self.canvas = canvas
        self.dock_widget = dock_widget
        
        self.layer = None
        self.current_lot_id = None
        self.vertex_marker = None
        
        self.setCursor(Qt.CrossCursor)
        
    def activate(self):
        """Called when tool is activated."""
        super().activate()
        self.canvas.setCursor(Qt.CrossCursor)
        print("Cemetery Manager: Click on map to place gravesite. Press Escape to cancel.")
        
    def deactivate(self):
        """Called when tool is deactivated."""
        if self.vertex_marker:
            self.canvas.scene().removeItem(self.vertex_marker)
            self.vertex_marker = None
        super().deactivate()
        
    def set_layer(self, layer):
        """Set the gravesite layer for digitizing."""
        self.layer = layer
        
    def set_current_lot(self, lot_id):
        """Set the current selected lot."""
        self.current_lot_id = lot_id
        
    def canvasReleaseEvent(self, event):
        """Handle canvas release event - capture point."""
        if event.button() != Qt.LeftButton:
            return
            
        if not self.layer:
            QMessageBox.warning(
                self.canvas,
                "No Layer",
                "Please select a gravesite layer first."
            )
            return
            
        if not self.current_lot_id:
            QMessageBox.warning(
                self.canvas,
                "No Lot Selected",
                "Please select a Lot first before digitizing a gravesite."
            )
            return
            
        try:
            point = self.toMapCoordinates(event.pos())
            
            if point:
                self._digitize_at_point(point)
                
        except Exception as e:
            QMessageBox.critical(
                self.canvas,
                "Error",
                f"Failed to digitize: {str(e)}"
            )
            
    def keyPressEvent(self, event):
        """Handle key press events."""
        if event.key() == Qt.Key_Escape:
            self._cancel_digitizing()
            event.accept()
        else:
            super().keyPressEvent(event)
            
    def _digitize_at_point(self, point):
        """Digitize a gravesite at the given point."""
        try:
            if isinstance(point, tuple):
                geometry = QgSGeometry.fromPoint(QgSPoint(point[0], point[1]))
            else:
                geometry = QgSGeometry.fromPoint(point)
            
            self.gravesite_digitized.emit(geometry)
            
        except Exception as e:
            print(f"Cemetery Manager Error: {str(e)}")
            QMessageBox.critical(
                self.canvas,
                "Error",
                f"Failed to digitize: {str(e)}"
            )
            
    def _cancel_digitizing(self):
        """Cancel the digitizing operation."""
        if self.vertex_marker:
            self.canvas.scene().removeItem(self.vertex_marker)
            self.vertex_marker = None
            
        print("Cemetery Manager: Digitizing cancelled")
        self.canvas.unsetMapTool(self)
