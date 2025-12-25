from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import get_db

router = APIRouter(prefix="/repair-tasks", tags=["repair_tasks"])


@router.get("", response_model=List[schemas.RepairTask])
def list_repair_tasks(
    order_id: Optional[int] = Query(default=None),
    technician_id: Optional[int] = Query(default=None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return crud.get_repair_tasks(db, skip=skip, limit=limit, order_id=order_id, technician_id=technician_id)


@router.get("/{task_id}", response_model=schemas.RepairTask)
def get_repair_task(task_id: int, db: Session = Depends(get_db)):
    obj = crud.get_repair_task(db, task_id=task_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Repair task not found")
    return obj


@router.get("/{task_id}/part-usages", response_model=List[schemas.PartUsage])
def list_task_part_usages(task_id: int, db: Session = Depends(get_db)):
    if not crud.get_repair_task(db, task_id=task_id):
        raise HTTPException(status_code=404, detail="Repair task not found")
    return crud.get_part_usages(db, skip=0, limit=1000, task_id=task_id)


@router.post("/{task_id}/complete", response_model=schemas.RepairTask)
def complete_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_repair_task(db, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Repair task not found")
    if task.status == "completed":
        return task
    db.execute(
        text("UPDATE repair_task SET status = 'completed', end_time = COALESCE(end_time, CURRENT_TIMESTAMP) WHERE id = :id"),
        {"id": task_id},
    )
    crud.commit_or_rollback(db)
    return crud.get_repair_task(db, task_id=task_id)


@router.post("/{task_id}/use-parts", status_code=status.HTTP_201_CREATED)
def use_parts_in_task(task_id: int, payload: schemas.UsePartsRequest, db: Session = Depends(get_db)):
    task = crud.get_repair_task(db, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Repair task not found")

    created_ids: list[int] = []
    try:
        for item in payload.parts:
            part = crud.get_part(db, part_id=item.part_id)
            if not part:
                raise HTTPException(status_code=400, detail=f"part_id not found: {item.part_id}")

            usage = models.PartUsage(
                repair_task_id=task_id,
                part_id=item.part_id,
                quantity_used=item.quantity,
                unit_cost=part.selling_price,
            )
            db.add(usage)
            db.flush()
            created_ids.append(usage.id)

        crud.commit_or_rollback(db)
        return {"success": True, "task_id": task_id, "created_part_usage_ids": created_ids}
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))



@router.post("", response_model=schemas.RepairTask, status_code=status.HTTP_201_CREATED)
def create_repair_task(payload: schemas.RepairTaskCreate, db: Session = Depends(get_db)):
    if not crud.get_repair_order(db, order_id=payload.repair_order_id):
        raise HTTPException(status_code=400, detail="repair_order_id not found")
    if not crud.get_technician(db, technician_id=payload.technician_id):
        raise HTTPException(status_code=400, detail="technician_id not found")
    return crud.create_repair_task(db, payload)


@router.patch("/{task_id}", response_model=schemas.RepairTask)
def update_repair_task(task_id: int, payload: schemas.RepairTaskUpdate, db: Session = Depends(get_db)):
    obj = crud.update_repair_task(db, task_id=task_id, task=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Repair task not found")
    return obj


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_repair_task(task_id: int, db: Session = Depends(get_db)):
    if not crud.delete_repair_task(db, task_id=task_id):
        raise HTTPException(status_code=404, detail="Repair task not found")
    return None


