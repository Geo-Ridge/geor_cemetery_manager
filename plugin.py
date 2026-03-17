# -*- coding: utf-8 -*-
"""
Cemetery Manager Plugin

Main plugin class that registers the dock widget with QGIS.
"""

import os
from qgis.PyQt.QtCore import Qt, QObject
from qgis.PyQt.QtWidgets import QAction, QDockWidget
from qgis.PyQt.QtGui import QIcon


class CemeteryManagerPlugin(QObject):
    """Main plugin class for Cemetery Manager."""

    def __init__(self, iface):
        super().__init__()
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.dock_widget = None
        self.actions = []
        self.menu = '&GeoR Cemetery Manager'

    def initGui(self):
        from .dock import CemeteryDockWidgetImpl

        icon_path = os.path.join(self.plugin_dir, 'icon.svg')
        self.action = QAction(QIcon(icon_path), 'GeoR Cemetery Manager', self.iface.mainWindow())
        self.action.triggered.connect(self.run)

        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu(self.menu, self.action)
        self.actions.append(self.action)

        self.dock_widget = QDockWidget("GeoR Cemetery Manager", self.iface.mainWindow())
        self.dock_widget.setObjectName("CemeteryManagerDock")

        content = CemeteryDockWidgetImpl(self.iface)
        self.dock_widget.setWidget(content)

        self.iface.addDockWidget(Qt.LeftDockWidgetArea, self.dock_widget)

    def run(self):
        if self.dock_widget:
            self.dock_widget.show()
            self.dock_widget.raise_()

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(self.menu, action)
            self.iface.removeToolBarIcon(action)

        if self.dock_widget:
            self.iface.removeDockWidget(self.dock_widget)
            self.dock_widget = None


def classFactory(iface):
    return CemeteryManagerPlugin(iface)
