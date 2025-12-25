from __future__ import annotations

from typing import Annotated, Optional

from fastapi import Query

Skip = Annotated[int, Query(ge=0, description="Offset (сколько пропустить)")]
Limit = Annotated[int, Query(ge=1, le=1000, description="Лимит (сколько вернуть, max=1000)")]


def clamp_limit(limit: Optional[int], default: int = 100) -> int:
    if limit is None:
        return default
    return min(max(limit, 1), 1000)



