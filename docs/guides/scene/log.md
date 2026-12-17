# Logging

Py-GDK exposes Python-style logging for debugging package behavior.

```python
from logging import getLogger

logger = getLogger("my-game")
logger.info("Game started")
```

Enable Py-GDK debug profile flags to inspect benchmark output, GUI positions,
and colliders.

[Back to guides](../../guides.md)
