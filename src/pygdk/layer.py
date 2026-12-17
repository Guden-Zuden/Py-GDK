from .base import *
from . import profile
from . import GUI as _GUI
from . import event as _event
from .time import BenchMark as _BenchMark
from .exceptions import *

from typing import Any as _Any, Optional as _Optional


class Layer:
    PERMISSIONS: list[_Any] = [
        _GUI.Label,
        _GUI.Box,
        _GUI.Button,
        _GUI.ImageButton,
        _GUI.Image,
        _GUI.VerticalAlignContainer,
        _GUI.HorizontalAlignContainer,
        _GUI.GridContainer,
        _GUI.TabContainer,
        _GUI.HorizontalScrollBar,
        _GUI.VerticalScrollBar,
        _GUI.ToolBar,
    ]

    def __init__(self) -> None:
        self._GUIComponent_stack: list[_GUI.base.Element] = []
        self.docking_manager = _GUI.DockingManager(profile.width, profile.height)

    def attach(self, *components: _GUI.base.Element):
        for component in components:
            if any(issubclass(type(component), cls) for cls in Layer.PERMISSIONS):
                self._GUIComponent_stack.append(component)
                component.parent = self
                if (
                    profile._gdk_executed
                ):  # 実行中にGUI componentが追加されたときにイベント登録
                    # component._regist_events()
                    pass
            else:
                raise AttachPermissionError(component, self)

    def update(self):
        with _BenchMark(f"{self}.update()"):
            self.docking_manager.update()

            for component in reversed(self._GUIComponent_stack):
                with _BenchMark(f"{component}.update()"):
                    component.update()

    def draw(self):
        with _BenchMark(f"{self}.draw()"):
            import pygame

            for component in self._GUIComponent_stack:
                component.draw()
                # component.surface
                component.flush()


class LayerObject(_event.EventObject):
    """NOT YET. DO NOT USE."""

    pass


class LayerManager:
    current_layer: _Optional[Layer] = None
    layer_stack: dict[str, Layer] = {}

    @staticmethod
    def pushLayer(layer_name: str, layer: Layer):
        if LayerManager.current_layer is None:
            LayerManager.current_layer = layer

        if layer_name in LayerManager.layer_stack.keys():
            raise Exception(
                f"[LayerManager.pushLayer] duplicated layer_name: {layer_name}"
            )

        LayerManager.layer_stack[layer_name] = layer

    @staticmethod
    def changeLayer(layer_name: str):
        if layer_name not in LayerManager.layer_stack.keys():
            raise Exception(
                f"[LayerManager.changeLayer] Not found layer_name: {layer_name}"
            )
        LayerManager.current_layer = LayerManager.layer_stack[layer_name]

    @staticmethod
    def update():
        if LayerManager.current_layer is not None:
            LayerManager.current_layer.update()

    @staticmethod
    def draw():
        if LayerManager.current_layer is not None:
            LayerManager.current_layer.draw()
