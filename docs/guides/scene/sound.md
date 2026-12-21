# Sound

`GDK.sound` loads and plays sound effects (SE) and background music (BGM).
The functions are also exposed directly on `GDK.sound`; you do not need to
create an `AudioManager` instance. The loaded sounds and volume settings are
shared for the lifetime of the Python process.

## Initialize and load audio

```python
from pathlib import Path
import pygdk as GDK

GDK.init(title="My Game")

audio_dir = Path(__file__).parent / "assets" / "audio"
GDK.sound.load_se("confirm", audio_dir / "confirm.wav")
GDK.sound.load_bgm("stage", audio_dir / "stage.ogg")

GDK.sound.set_se_volume(0.25)
GDK.sound.set_bgm_volume(0.15)
GDK.sound.play_bgm("stage")
GDK.sound.play_se("confirm")

GDK.run()
```

When the scene ends, stop the music if it should not continue:

```python
GDK.sound.stop_bgm()
```

Call `GDK.init()` before loading sounds; it initializes Pygame's mixer. Keep
audio paths relative to your project (the example resolves them relative to
the Python file), and use a format supported by the installed pygame-ce audio
mixer. Load each sound once during startup, not every time a scene is entered.
Names such as `"confirm"` and `"stage"` are application-chosen keys, not file
paths; keep names unique within each category.

## API reference

| Function | Description |
| --- | --- |
| `load_se(name, filepath)` | Load a sound effect under `name`. |
| `load_bgm(name, filepath)` | Load a background track under `name`. |
| `play_se(name, max_time=0, fade_ms=0)` | Play a loaded sound effect. `max_time` and `fade_ms` are milliseconds; zero means no time limit and no fade-in. |
| `play_bgm(name)` | Stop the current BGM and play the named track in a loop. |
| `stop_se(name)` | Stop the named sound effect if it is loaded. |
| `stop_bgm()` | Stop the current BGM. |
| `set_se_volume(value)` | Set the volume used when playing sound effects. |
| `set_bgm_volume(value)` | Set the volume used when starting BGM. |

These are module-level aliases for the static `AudioManager` methods, so either
`GDK.sound.play_se("confirm")` or
`GDK.sound.AudioManager.play_se("confirm")` works. Creating
`GDK.sound.AudioManager()` does not create an isolated audio manager.

## Volume and playback behavior

Both volume levels default to `0.1` (10%). Pass a value from `0.0` to `1.0`;
lower it if playback is too loud. A value above `1.0` is rejected with a
message and the previous setting is retained. The SE volume is applied when an
SE starts, and the BGM volume when a track starts; changing a setting does not
adjust audio that is already playing.

`play_bgm()` loops the selected track continuously. Calling it with another
name stops the previous track first. Use `stop_bgm()` when leaving a scene or
when music should end. Replaying a particular SE stops its previous playback
before starting it again, so the same loaded SE does not overlap itself.

## Common issues

- Load a sound before calling `play_se()` or `play_bgm()`. An unknown name
  passed to a play function raises `ValueError`.
- `stop_se()` prints a message if the name is not loaded; `stop_bgm()` prints a
  message if no BGM has been started yet.
- Loading the same name more than once adds another entry, while playback
  resolves the first matching entry. Use unique names and load each asset only
  once.
- If mixer initialization or file loading fails, check that the machine has a
  usable audio device and that the asset path and file format are valid.

[Back to guides](../../guides.md)
