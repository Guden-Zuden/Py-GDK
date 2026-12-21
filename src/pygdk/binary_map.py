"""Versioned binary tilemap bundle serialization."""

from __future__ import annotations

import json
import os
import pathlib
import struct
import tempfile
import zipfile
from dataclasses import dataclass
from typing import Any

_FORMAT = "pygdk-tilemap"
_VERSION = 1
_MANIFEST = "manifest.json"
_MAX_MANIFEST_SIZE = 1_048_576
_INT32_MAX = 2**31 - 1


@dataclass
class BinaryMapLayer:
    name: str
    data: list[list[int]]


@dataclass
class BinaryMapContents:
    width: int
    height: int
    tile_size: int
    layers: list[BinaryMapLayer]
    sprites: list[bytes]


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key {key!r}")
        result[key] = value
    return result


def _is_positive_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _require_positive_int(value: Any, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ValueError(f"{field} must be a positive integer")
    return value


def _require_nonnegative_int(value: Any, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(f"{field} must be a non-negative integer")
    return value


def _require_layer_names(value: Any) -> list[str]:
    if not isinstance(value, list):
        raise ValueError("layer_names must be an array")
    names: list[str] = []
    for name in value:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("layer names must be non-empty strings")
        names.append(name)
    if len(set(names)) != len(names):
        raise ValueError("layer names must be unique")
    return names


def _sprite_name(index: int) -> str:
    return f"sprites/{index:06d}.png"


def _layer_name(index: int) -> str:
    return f"layers/{index:04d}.bin"


def write_binary_map(
    path: str | pathlib.Path,
    width: int,
    height: int,
    tile_size: int,
    layers: list[tuple[str, list[list[int]]]],
    sprites: list[bytes],
) -> None:
    """Write a self-contained .pgmap archive with PNG tiles and int32 layers."""
    destination = pathlib.Path(path)
    if not _is_positive_int(width) or not _is_positive_int(height):
        raise ValueError("Binary tilemap dimensions must be positive integers.")
    if not _is_positive_int(tile_size):
        raise ValueError("Binary tilemap tile_size must be a positive integer.")

    layer_names: set[str] = set()
    encoded_layers: list[bytes] = []
    for name, rows in layers:
        if not isinstance(name, str) or not name.strip() or name in layer_names:
            raise ValueError("Binary tilemap layer names must be unique and non-empty.")
        layer_names.add(name)
        if len(rows) != height or any(len(row) != width for row in rows):
            raise ValueError(f"Binary tilemap layer {name!r} has invalid dimensions.")
        values = [value for row in rows for value in row]
        if any(
            not isinstance(value, int)
            or isinstance(value, bool)
            or value < -1
            or value > _INT32_MAX
            for value in values
        ):
            raise ValueError(
                f"Binary tilemap layer {name!r} contains an invalid tile value."
            )
        encoded_layers.append(struct.pack(f"<{len(values)}i", *values))

    if any(not isinstance(sprite, bytes) or not sprite for sprite in sprites):
        raise ValueError("Binary tilemap sprites must be non-empty byte strings.")

    manifest = {
        "format": _FORMAT,
        "version": _VERSION,
        "width": width,
        "height": height,
        "tile_size": tile_size,
        "layer_names": [name for name, _ in layers],
        "sprite_count": len(sprites),
    }
    manifest_bytes = json.dumps(
        manifest, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    if len(manifest_bytes) > _MAX_MANIFEST_SIZE:
        raise ValueError("Binary tilemap manifest is too large.")

    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.",
        suffix=".tmp",
        dir=destination.parent,
    )
    os.close(file_descriptor)
    temporary_path = pathlib.Path(temporary_name)
    try:
        with zipfile.ZipFile(
            temporary_path,
            "w",
            compression=zipfile.ZIP_DEFLATED,
        ) as archive:
            archive.writestr(_MANIFEST, manifest_bytes)
            for index, encoded_layer in enumerate(encoded_layers):
                archive.writestr(_layer_name(index), encoded_layer)
            for index, sprite in enumerate(sprites):
                archive.writestr(_sprite_name(index), sprite)
        os.replace(temporary_path, destination)
    finally:
        try:
            temporary_path.unlink()
        except FileNotFoundError:
            pass


def read_binary_map(path: str | pathlib.Path) -> BinaryMapContents:
    """Read and validate a .pgmap archive without extracting archive paths."""
    source = pathlib.Path(path)
    try:
        with zipfile.ZipFile(source, "r") as archive:
            entries = archive.infolist()
            names = [entry.filename for entry in entries]
            if len(names) != len(set(names)) or _MANIFEST not in names:
                raise ValueError("archive has duplicate entries or no manifest")
            manifest_info = archive.getinfo(_MANIFEST)
            if manifest_info.file_size > _MAX_MANIFEST_SIZE:
                raise ValueError("manifest is too large")
            manifest = json.loads(
                archive.read(_MANIFEST).decode("utf-8"),
                object_pairs_hook=_reject_duplicate_keys,
            )

            if not isinstance(manifest, dict):
                raise ValueError("manifest root must be an object")
            if set(manifest) != {
                "format",
                "version",
                "width",
                "height",
                "tile_size",
                "layer_names",
                "sprite_count",
            }:
                raise ValueError("manifest has missing or unexpected fields")
            version = manifest.get("version")
            if (
                manifest.get("format") != _FORMAT
                or not _is_positive_int(version)
                or version != _VERSION
            ):
                raise ValueError("unsupported format or version")
            width = _require_positive_int(manifest.get("width"), "width")
            height = _require_positive_int(manifest.get("height"), "height")
            tile_size = _require_positive_int(manifest.get("tile_size"), "tile_size")
            layer_names = _require_layer_names(manifest.get("layer_names"))
            sprite_count = _require_nonnegative_int(
                manifest.get("sprite_count"), "sprite_count"
            )
            if len(layer_names) + sprite_count + 1 != len(names):
                raise ValueError("archive entry count does not match the manifest")

            expected_names = {
                _MANIFEST,
                *(_layer_name(index) for index in range(len(layer_names))),
                *(_sprite_name(index) for index in range(sprite_count)),
            }
            if set(names) != expected_names:
                raise ValueError("archive entries do not match the manifest")

            expected_layer_size = width * height * 4
            layers: list[BinaryMapLayer] = []
            for index, name in enumerate(layer_names):
                archive_name = _layer_name(index)
                if archive.getinfo(archive_name).file_size != expected_layer_size:
                    raise ValueError(f"layer {name!r} has an invalid byte length")
                raw_data = archive.read(archive_name)
                values = struct.unpack(f"<{width * height}i", raw_data)
                if any(value < -1 for value in values):
                    raise ValueError(f"layer {name!r} contains an invalid tile value")
                rows = [
                    list(values[row * width : (row + 1) * width])
                    for row in range(height)
                ]
                layers.append(BinaryMapLayer(name, rows))

            sprites = []
            for index in range(sprite_count):
                sprite = archive.read(_sprite_name(index))
                if not sprite:
                    raise ValueError(f"sprite {index} is empty")
                sprites.append(sprite)
    except (
        zipfile.BadZipFile,
        json.JSONDecodeError,
        UnicodeDecodeError,
        KeyError,
        NotImplementedError,
        RuntimeError,
        struct.error,
    ) as error:
        raise ValueError(f"Invalid binary tilemap in {source}: {error}") from error

    return BinaryMapContents(width, height, tile_size, layers, sprites)
