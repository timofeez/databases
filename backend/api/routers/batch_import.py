from __future__ import annotations

import logging
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

import crud
import schemas
from database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/batch-import", tags=["batch_import"])


@router.post("/clients")
def batch_import_clients(
    items: List[schemas.ClientCreate],
    stop_on_error: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    results: Dict[str, Any] = {"success": 0, "errors": []}
    for idx, item in enumerate(items):
        try:
            crud.create_client(db, item)
            results["success"] += 1
        except Exception as e:
            msg = f"row {idx + 1}: {e}"
            results["errors"].append(msg)
            logger.error("batch import clients error: %s", msg)
            if stop_on_error:
                break
    return results


@router.post("/repair-orders")
def batch_import_repair_orders(
    items: List[schemas.RepairOrderCreate],
    stop_on_error: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    results: Dict[str, Any] = {"success": 0, "errors": []}
    for idx, item in enumerate(items):
        try:
            crud.create_repair_order(db, item)
            results["success"] += 1
        except Exception as e:
            msg = f"row {idx + 1}: {e}"
            results["errors"].append(msg)
            logger.error("batch import repair_orders error: %s", msg)
            if stop_on_error:
                break
    return results






