from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import text

import crud
import schemas
from database import get_db

router = APIRouter(prefix="/parts", tags=["parts"])


@router.get("", response_model=List[schemas.Part])
def list_parts(
    category: Optional[str] = Query(default=None),
    low_stock: bool = Query(default=False, description="Только запчасти с низким остатком (<= min_stock_level)"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return crud.get_parts(db, skip=skip, limit=limit, category=category, low_stock=low_stock)


@router.get("/{part_id}", response_model=schemas.Part)
def get_part(part_id: int, db: Session = Depends(get_db)):
    obj = crud.get_part(db, part_id=part_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Part not found")
    return obj


@router.post("", response_model=schemas.Part, status_code=status.HTTP_201_CREATED)
def create_part(payload: schemas.PartCreate, db: Session = Depends(get_db)):
    return crud.create_part(db, payload)

@router.post("/{part_id}/restock", response_model=schemas.Part)
def restock_part(part_id: int, quantity: int = Query(..., ge=1), db: Session = Depends(get_db)):
    obj = crud.get_part(db, part_id=part_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Part not found")
    db.execute(text("UPDATE part SET quantity_in_stock = quantity_in_stock + :q WHERE id = :id"), {"q": quantity, "id": part_id})
    crud.commit_or_rollback(db)
    return crud.get_part(db, part_id=part_id)


@router.patch("/{part_id}", response_model=schemas.Part)
def update_part_catalog(part_id: int, payload: schemas.PartUpdate, db: Session = Depends(get_db)):
    if payload.quantity_in_stock is not None:
        raise HTTPException(status_code=400, detail="quantity_in_stock is managed via /restock and parts usage")
    obj = crud.update_part(db, part_id=part_id, part=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Part not found")
    return obj


@router.delete("/{part_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_part(part_id: int, db: Session = Depends(get_db)):
    if not crud.delete_part(db, part_id=part_id):
        raise HTTPException(status_code=404, detail="Part not found")
    return None


