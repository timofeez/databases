from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

import crud
import schemas
from database import get_db

router = APIRouter(prefix="/repair-history", tags=["repair_history"])


@router.get("", response_model=List[schemas.RepairHistory])
def list_repair_history(
    instrument_id: Optional[int] = Query(default=None),
    repair_order_id: Optional[int] = Query(default=None),
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    return crud.get_repair_history(db, skip=skip, limit=limit, instrument_id=instrument_id, repair_order_id=repair_order_id)


@router.get("/{history_id}", response_model=schemas.RepairHistory)
def get_repair_history_item(history_id: int, db: Session = Depends(get_db)):
    obj = crud.get_repair_history_item(db, history_id=history_id)
    if not obj:
        raise HTTPException(status_code=404, detail="History item not found")
    return obj


@router.post("", response_model=schemas.RepairHistory)
def create_repair_history(payload: schemas.RepairHistoryCreate, db: Session = Depends(get_db)):
    return crud.create_repair_history(db, payload)


@router.patch("/{history_id}", response_model=schemas.RepairHistory)
def update_repair_history(history_id: int, payload: schemas.RepairHistoryUpdate, db: Session = Depends(get_db)):
    obj = crud.update_repair_history(db, history_id=history_id, history=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="History item not found")
    return obj


@router.delete("/{history_id}", status_code=204)
def delete_repair_history(history_id: int, db: Session = Depends(get_db)):
    if not crud.delete_repair_history(db, history_id=history_id):
        raise HTTPException(status_code=404, detail="History item not found")
    return None


