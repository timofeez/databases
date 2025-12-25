from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import crud
import schemas
from database import get_db

router = APIRouter(prefix="/part-usages", tags=["part_usages"])


@router.get("", response_model=List[schemas.PartUsage])
def list_part_usages(task_id: Optional[int] = Query(default=None), skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_part_usages(db, skip=skip, limit=limit, task_id=task_id)


@router.get("/{usage_id}", response_model=schemas.PartUsage)
def get_part_usage(usage_id: int, db: Session = Depends(get_db)):
    obj = crud.get_part_usage(db, usage_id=usage_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Part usage not found")
    return obj


@router.post("", response_model=schemas.PartUsage, status_code=status.HTTP_201_CREATED)
def create_part_usage(payload: schemas.PartUsageCreate, db: Session = Depends(get_db)):
    if not crud.get_repair_task(db, task_id=payload.repair_task_id):
        raise HTTPException(status_code=400, detail="repair_task_id not found")
    if not crud.get_part(db, part_id=payload.part_id):
        raise HTTPException(status_code=400, detail="part_id not found")
    return crud.create_part_usage(db, payload)


@router.patch("/{usage_id}", response_model=schemas.PartUsage)
def update_part_usage(usage_id: int, payload: schemas.PartUsageUpdate, db: Session = Depends(get_db)):
    obj = crud.update_part_usage(db, usage_id=usage_id, usage=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Part usage not found")
    return obj


@router.delete("/{usage_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_part_usage(usage_id: int, db: Session = Depends(get_db)):
    if not crud.delete_part_usage(db, usage_id=usage_id):
        raise HTTPException(status_code=404, detail="Part usage not found")
    return None


