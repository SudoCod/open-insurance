# open-insurance-common (`oi_common`)

Shared building blocks for the open-insurance Python (Flask) services:
request context, database and tenant isolation, and API conventions.

## Using it in a service

In the service's `pyproject.toml`:

```toml
[project]
dependencies = ["open-insurance-common"]

[tool.uv.sources]
open-insurance-common = { workspace = true }
```

Then add the service to `members` in the root `pyproject.toml` and run `uv sync`.

```python
import oi_common
```
