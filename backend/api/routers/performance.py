from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db

router = APIRouter(prefix="/performance", tags=["performance"])


PERFORMANCE_PRESETS: Dict[str, Dict[str, Any]] = {
    "orders_by_status": {
        "description": "where + order by по status/created_at (демонстрация индекса на status/created_at)",
        "sql": text(
            """
            explain (analyze, buffers, format text)
            select id, order_number, status, priority, created_at
            from repair_order
            where status = :status
            order by created_at desc
            limit :limit
            """
        ),
        "params": {"status": "completed", "limit": 50},
    }
}


@router.get("/presets")
def performance_presets():
    return {k: {"description": v["description"], "default_params": v["params"]} for k, v in PERFORMANCE_PRESETS.items()}


@router.post("/explain-analyze/{preset_key}")
def explain_analyze(preset_key: str, params: Dict[str, Any] | None = None, db: Session = Depends(get_db)):
    preset = PERFORMANCE_PRESETS.get(preset_key)
    if not preset:
        raise HTTPException(status_code=404, detail="unknown preset_key")
    merged = dict(preset["params"])
    if params:
        for k, v in params.items():
            if k in merged:
                merged[k] = v
    rows = db.execute(preset["sql"], merged)
    return {"preset": preset_key, "params": merged, "plan": [r[0] for r in rows]}






