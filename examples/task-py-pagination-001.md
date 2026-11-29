# Example task: paginating a sequence

**Task ID:** `py-pagination-001`

Implement `paginate(items, page, page_size)` in Python. Pages are one-based, results preserve input order, and a page beyond the available items returns an empty list. Explain how invalid inputs should behave and include boundary tests.

## Candidate submission B

```python
from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")


def paginate(items: Sequence[T], page: int, page_size: int) -> list[T]:
    start = (page - 1) * page_size
    return list(items[start : start + page_size])
```

The submission implements the normal slice calculation but does not define or validate behavior for zero or negative page numbers or page sizes. This deliberately small example gives reviewers enough context to discuss a concrete boundary defect without implying that the snippet came from a real codebase.
