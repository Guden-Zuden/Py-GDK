"""Compatibility entry point for the tilemap editor."""

from .Editor.canvas import MapCanvas as _MapCanvas
from .Editor.editor import TilemapEditor as _TilemapEditor
from .Editor.editor import main, open_editor
from .Editor.tiles import TilePreview as _TilePreview

__all__ = ["_MapCanvas", "_TilePreview", "_TilemapEditor", "main", "open_editor"]

if __name__ == "__main__":
    main()
