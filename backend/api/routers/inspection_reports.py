from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import crud
import schemas
from database import get_db

router = APIRouter(prefix="/inspection-reports", tags=["inspection_reports"])


@router.get("", response_model=List[schemas.InspectionReport])
def list_inspection_reports(
    order_id: Optional[int] = Query(default=None),
    technician_id: Optional[int] = Query(default=None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return crud.get_inspection_reports(db, skip=skip, limit=limit, order_id=order_id, technician_id=technician_id)


@router.get("/{report_id}", response_model=schemas.InspectionReport)
def get_inspection_report(report_id: int, db: Session = Depends(get_db)):
    obj = crud.get_inspection_report(db, report_id=report_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Inspection report not found")
    return obj


@router.post("", response_model=schemas.InspectionReport, status_code=status.HTTP_201_CREATED)
def create_inspection_report(payload: schemas.InspectionReportCreate, db: Session = Depends(get_db)):
    if not crud.get_repair_order(db, order_id=payload.repair_order_id):
        raise HTTPException(status_code=400, detail="repair_order_id not found")
    if not crud.get_technician(db, technician_id=payload.technician_id):
        raise HTTPException(status_code=400, detail="technician_id not found")
    return crud.create_inspection_report(db, payload)


@router.patch("/{report_id}", response_model=schemas.InspectionReport)
def update_inspection_report(report_id: int, payload: schemas.InspectionReportUpdate, db: Session = Depends(get_db)):
    obj = crud.update_inspection_report(db, report_id=report_id, report=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Inspection report not found")
    return obj


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inspection_report(report_id: int, db: Session = Depends(get_db)):
    if not crud.delete_inspection_report(db, report_id=report_id):
        raise HTTPException(status_code=404, detail="Inspection report not found")
    return None


