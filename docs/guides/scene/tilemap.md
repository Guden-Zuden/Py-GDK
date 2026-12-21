# Tilemap

`Tilemap` renders map sprite data and exposes a viewport for drawing.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Tilemap` | `Scene` | Optional `Sprite`; optional `MapData` can be assigned later. |
| `Sprite` | `Tilemap` or `Entity` | A loaded sprite sheet or generated surfaces. |

```python
tilemap = GDK.Scene.Tilemap(sprite=sprite)
scene = GDK.scene.Scene(tilemap=tilemap)
GDK.scene.SceneManager.push_scene(scene_name="game", scene=scene)
```

## Map JSON format

`Tilemap.load(path)` expects a JSON object with positive integer `width` and
`height`, and a `layers` array. Every layer needs a unique, non-empty `name`
and a rectangular `data` array whose row and column counts match the map
dimensions. Tile values must be `-1` (an empty cell) or a non-negative
sprite/tile index.

```json
{
  "width": 2,
  "height": 1,
  "layers": [
    { "name": "ground", "data": [[-1, 0]] },
    { "name": "collision", "data": [[-1, 1]] }
  ]
}
```

The `collision` layer is optional. Invalid JSON, duplicate object keys, and
invalid map data raise `ValueError`; the currently loaded map remains unchanged
if a reload fails.

## Binary map bundles

The editor can also save `.pgmap` bundles. A bundle is a versioned archive
containing the map dimensions and layer names, signed 32-bit binary tile data,
and each loaded tile image as an embedded PNG. This keeps maps and their
currently loaded sprites together without relying on the original image paths.
`Tilemap.load("level.pgmap")` loads the map and uses its embedded sprites;
JSON maps remain supported for import and export.

## Tilemap editor

Run the standalone editor with:

```shell
python -m pygdk.Editor
python -m pygdk.Editor --tileset assets/tiles.png --map assets/level.json
python -m pygdk.Editor --map assets/level.pgmap
```

The tile sheet is optional at startup. The **File → Load Sprites...** action
can add one or more sprite sheets later; each is sliced using the configured
tile size, spacing, and offsets. Maps can be created and saved before sprites
are loaded. By default, Save writes `map.pgmap`, including the loaded tile
images. Use a `.json` path in **Save As** to export the map-only JSON format.
`python -m pygdk.tilemap_editor` remains available as a compatible entry point.

Or launch it from Python while no game display is active:

```python
GDK.open_tilemap_editor()
GDK.open_tilemap_editor("assets/tiles.png", "assets/level.json")
```

The Py-GDK `ToolBar` **File** menu provides **New Level**, **Open**, **Save**,
**Save As**, **Load Sprites...**, and **Exit**. New levels ask for width and
height; opening or replacing a dirty map asks whether to save first. Sidebar
buttons add layers, select the collision layer, and switch between layers.
Choose **Tools → Paint** or **Tools → Flood Fill**, then left-click or drag on
the map. Paint strokes fill cells between sampled frames; right-click erases
to `-1` (or removes collision cells), and Flood Fill replaces the
four-connected region under the pointer. The mouse wheel scrolls the map or
palette; **Ctrl+wheel** zooms around the pointer. **View** menu actions provide
zoom in, zoom out, and reset. Hold **WASD** to smoothly pan the map view; Shift
does not move the map. Ground painting becomes available after loading sprites.
Close the editor window to quit. The initial map has `ground` and `collision`
layers filled with `-1`.

[Back to guides](../../guides.md)
