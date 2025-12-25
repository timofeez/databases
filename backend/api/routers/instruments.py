from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import crud
import schemas
from database import get_db

router = APIRouter(prefix="/instruments", tags=["instruments"])


@router.get("", response_model=List[schemas.Instrument])
def list_instruments(
    client_id: Optional[int] = Query(default=None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return crud.get_instruments(db, skip=skip, limit=limit, client_id=client_id)


@router.get("/{instrument_id}", response_model=schemas.Instrument)
def get_instrument(instrument_id: int, db: Session = Depends(get_db)):
    obj = crud.get_instrument(db, instrument_id=instrument_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Instrument not found")
    return obj


@router.get("/{instrument_id}/repair-orders", response_model=List[schemas.RepairOrder])
def list_instrument_orders(instrument_id: int, db: Session = Depends(get_db)):
    if not crud.get_instrument(db, instrument_id=instrument_id):
        raise HTTPException(status_code=404, detail="Instrument not found")
    return crud.get_repair_orders(db, skip=0, limit=1000, instrument_id=instrument_id)


@router.get("/{instrument_id}/history", response_model=List[schemas.RepairHistory])
def list_instrument_history(instrument_id: int, skip: int = 0, limit: int = 200, db: Session = Depends(get_db)):
    if not crud.get_instrument(db, instrument_id=instrument_id):
        raise HTTPException(status_code=404, detail="Instrument not found")
    return crud.get_repair_history(db, skip=skip, limit=limit, instrument_id=instrument_id)


@router.post("", response_model=schemas.Instrument, status_code=status.HTTP_201_CREATED)
def create_instrument(payload: schemas.InstrumentCreate, db: Session = Depends(get_db)):
    if not crud.get_client(db, client_id=payload.client_id):
        raise HTTPException(status_code=400, detail="client_id not found")
    return crud.create_instrument(db, payload)


@router.patch("/{instrument_id}", response_model=schemas.Instrument)
def update_instrument_state(instrument_id: int, payload: schemas.InstrumentUpdate, db: Session = Depends(get_db)):
    if payload.client_id is not None:
        raise HTTPException(status_code=400, detail="client_id is immutable; register a new instrument if needed")
    obj = crud.update_instrument(db, instrument_id=instrument_id, instrument=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Instrument not found")
    return obj


@router.delete("/{instrument_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_instrument(instrument_id: int, db: Session = Depends(get_db)):
    if not crud.delete_instrument(db, instrument_id=instrument_id):
        raise HTTPException(status_code=404, detail="Instrument not found")
    return None


