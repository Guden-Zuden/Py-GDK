# Exceptions

## AttachPermissionError

Raised when a GUI or scene object is attached to an unsupported target.

```python
try:
    layer.attach(component)
except GDK.exceptions.AttachPermissionError as error:
    print(error)
```

[Back to guides](../../guides.md)
