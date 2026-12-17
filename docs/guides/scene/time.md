# Time

The global `GDK.time.dt` value is the elapsed time in seconds for the latest
frame.

```python
player.pos.x += speed * GDK.time.dt
```

Use `Timer` for elapsed time:

```python
timer = GDK.time.Timer()
timer.update()

print(timer.time)
```

Use `BenchMark` as a context manager to measure a block of code:

```python
with GDK.time.BenchMark("update"):
    update_game()
```

[Back to guides](../../guides.md)
