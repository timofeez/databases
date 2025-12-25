from __future__ import annotations

from __future__ import annotations

import random
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import text

import crud
import models
import schemas
from database import get_db

router = APIRouter(prefix="/repair-orders", tags=["repair_orders"])

def _generate_order_number(db: Session) -> str:
    for _ in range(20):
        suffix = random.randint(1000, 9999)
        num = f"ORD-{datetime.utcnow():%Y%m%d-%H%M%S}-{suffix}"
        exists = db.execute(text("SELECT 1 FROM repair_order WHERE order_number = :n"), {"n": num}).first()
        if not exists:
            return num
    raise RuntimeError("Failed to generate unique order_number")

def _auto_assign_technician(db: Session) -> Optional[int]:
    # Простая стратегия: активный мастер с минимальным числом заказов in_progress.
    row = db.execute(
        text(
            """
            SELECT t.id
            FROM technician t
            LEFT JOIN repair_order ro
              ON ro.technician_id = t.id AND ro.status = 'in_progress'
            WHERE t.status = 'active'
            GROUP BY t.id
            ORDER BY COUNT(ro.id) ASC, t.id ASC
            LIMIT 1
            """
        )
    ).first()
    return int(row[0]) if row else None


@router.get("", response_model=List[schemas.RepairOrder])
def list_repair_orders(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    instrument_id: Optional[int] = Query(default=None),
    technician_id: Optional[int] = Query(default=None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return crud.get_repair_orders(
        db,
        skip=skip,
        limit=limit,
        status=status_filter,
        instrument_id=instrument_id,
        technician_id=technician_id,
    )


@router.get("/{order_id}", response_model=schemas.RepairOrder)
def get_repair_order(order_id: int, db: Session = Depends(get_db)):
    obj = crud.get_repair_order(db, order_id=order_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Repair order not found")
    return obj

@router.get("/{order_id}/details")
def get_repair_order_details(order_id: int, db: Session = Depends(get_db)):
    row = db.execute(text("SELECT * FROM repair_order_details WHERE id = :id"), {"id": order_id}).first()
    if not row:
        raise HTTPException(status_code=404, detail="Repair order not found")
    return dict(row._mapping)


@router.get("/{order_id}/tasks", response_model=List[schemas.RepairTask])
def list_order_tasks(order_id: int, db: Session = Depends(get_db)):
    if not crud.get_repair_order(db, order_id=order_id):
        raise HTTPException(status_code=404, detail="Repair order not found")
    return crud.get_repair_tasks(db, skip=0, limit=1000, order_id=order_id)


@router.get("/{order_id}/inspection-reports", response_model=List[schemas.InspectionReport])
def list_order_inspections(order_id: int, db: Session = Depends(get_db)):
    if not crud.get_repair_order(db, order_id=order_id):
        raise HTTPException(status_code=404, detail="Repair order not found")
    return crud.get_inspection_reports(db, skip=0, limit=1000, order_id=order_id)

@router.get("/{order_id}/history", response_model=List[schemas.RepairHistory])
def list_order_history(order_id: int, skip: int = 0, limit: int = 200, db: Session = Depends(get_db)):
    if not crud.get_repair_order(db, order_id=order_id):
        raise HTTPException(status_code=404, detail="Repair order not found")
    return crud.get_repair_history(db, skip=skip, limit=limit, repair_order_id=order_id)


@router.post("", response_model=schemas.RepairOrder, status_code=status.HTTP_201_CREATED)
def create_repair_order(payload: schemas.RepairOrderCreateRequest, db: Session = Depends(get_db)):
    if not crud.get_instrument(db, instrument_id=payload.instrument_id):
        raise HTTPException(status_code=400, detail="instrument_id not found")
    order = models.RepairOrder(
        instrument_id=payload.instrument_id,
        technician_id=None,
        order_number=_generate_order_number(db),
        problem_description=payload.problem_description,
        status="pending",
        priority=payload.priority.value if payload.priority else "normal",
        estimated_cost=None,
        actual_cost=None,
    )
    db.add(order)
    crud.commit_or_rollback(db)
    db.refresh(order)
    db.add(
        models.RepairHistory(
            instrument_id=order.instrument_id,
            repair_order_id=order.id,
            operation_type="created",
            operation_description="Order created via API",
            performed_by=None,
            cost=None,
        )
    )
    crud.commit_or_rollback(db)
    db.refresh(order)
    return order


@router.post("/{order_id}/assign", response_model=schemas.RepairOrder)
def assign_technician(order_id: int, payload: schemas.AssignTechnicianRequest, db: Session = Depends(get_db)):
    order = crud.get_repair_order(db, order_id=order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Repair order not found")
    if order.status in {"completed", "cancelled"}:
        raise HTTPException(status_code=400, detail="Cannot assign technician for completed/cancelled order")
    if payload.technician_id is not None:
        if not crud.get_technician(db, technician_id=payload.technician_id):
            raise HTTPException(status_code=400, detail="technician_id not found")
        tech_id = payload.technician_id
    else:
        tech_id = _auto_assign_technician(db)
        if tech_id is None:
            raise HTTPException(status_code=400, detail="No active technician available")
    order.technician_id = tech_id
    crud.commit_or_rollback(db)
    db.refresh(order)
    db.add(
        models.RepairHistory(
            instrument_id=order.instrument_id,
            repair_order_id=order.id,
            operation_type="assigned",
            operation_description=f"Technician assigned: {tech_id}",
            performed_by=tech_id,
            cost=None,
        )
    )
    crud.commit_or_rollback(db)
    db.refresh(order)
    return order


@router.post("/{order_id}/start", response_model=schemas.RepairOrder)
def start_order(order_id: int, db: Session = Depends(get_db)):
    order = crud.get_repair_order(db, order_id=order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Repair order not found")
    if order.status != "pending":
        raise HTTPException(status_code=400, detail="Order can be started only from pending status")
    if not order.technician_id:
        raise HTTPException(status_code=400, detail="Assign technician first")
    db.execute(
        text("UPDATE repair_order SET status = 'in_progress', start_date = COALESCE(start_date, CURRENT_DATE) WHERE id = :id"),
        {"id": order_id},
    )
    crud.commit_or_rollback(db)
    db.add(
        models.RepairHistory(
            instrument_id=order.instrument_id,
            repair_order_id=order.id,
            operation_type="started",
            operation_description="Order started",
            performed_by=order.technician_id,
            cost=None,
        )
    )
    crud.commit_or_rollback(db)
    return crud.get_repair_order(db, order_id=order_id)


@router.post("/{order_id}/complete")
def complete_order(order_id: int, db: Session = Depends(get_db)):
    try:
        db.execute(
            text(
                """
                UPDATE repair_task
                SET status = 'completed', end_time = CURRENT_TIMESTAMP
                WHERE repair_order_id = :order_id AND status <> 'completed'
                """
            ),
            {"order_id": order_id},
        )
        db.execute(
            text("UPDATE repair_order SET actual_cost = calculate_order_total_cost(:order_id) WHERE id = :order_id"),
            {"order_id": order_id},
        )
        db.execute(
            text("UPDATE repair_order SET status = 'completed', actual_completion_date = CURRENT_DATE WHERE id = :order_id"),
            {"order_id": order_id},
        )
        db.execute(
            text(
                """
                INSERT INTO repair_history (
                    instrument_id, repair_order_id, operation_type, operation_description, performed_by, operation_date
                )
                SELECT instrument_id, :order_id, 'completed', 'Order completed via API', technician_id, CURRENT_TIMESTAMP
                FROM repair_order
                WHERE id = :order_id
                """
            ),
            {"order_id": order_id},
        )
        crud.commit_or_rollback(db)
        return {"success": True, "order_id": order_id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{order_id}/tasks", response_model=schemas.RepairTask, status_code=status.HTTP_201_CREATED)
def add_task(order_id: int, payload: schemas.RepairTaskCreateRequest, db: Session = Depends(get_db)):
    order = crud.get_repair_order(db, order_id=order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Repair order not found")
    if not order.technician_id:
        raise HTTPException(status_code=400, detail="Assign technician first")
    task = models.RepairTask(
        repair_order_id=order_id,
        technician_id=order.technician_id,
        task_name=payload.task_name,
        task_type=payload.task_type,
        description=payload.description,
        status="pending",
        labor_cost=payload.labor_cost,
    )
    db.add(task)
    crud.commit_or_rollback(db)
    db.refresh(task)
    return task



@router.patch("/{order_id}", response_model=schemas.RepairOrder)
def update_repair_order(order_id: int, payload: schemas.RepairOrderUpdate, db: Session = Depends(get_db)):
    obj = crud.update_repair_order(db, order_id=order_id, order=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Repair order not found")
    return obj


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_repair_order(order_id: int, db: Session = Depends(get_db)):
    if not crud.delete_repair_order(db, order_id=order_id):
        raise HTTPException(status_code=404, detail="Repair order not found")
    return None


@router.post("/{order_id}/inspection", response_model=schemas.InspectionReport, status_code=status.HTTP_201_CREATED)
def create_inspection(order_id: int, payload: schemas.InspectionCreateRequest, db: Session = Depends(get_db)):
    order = crud.get_repair_order(db, order_id=order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Repair order not found")
    if not order.technician_id:
        raise HTTPException(status_code=400, detail="Assign technician first")
    report = models.InspectionReport(
        repair_order_id=order_id,
        technician_id=order.technician_id,
        defects_found=payload.defects_found,
        recommendations=payload.recommendations,
        estimated_repair_time=payload.estimated_repair_time,
        severity=payload.severity.value if payload.severity else None,
    )
    db.add(report)
    crud.commit_or_rollback(db)
    db.refresh(report)
    return report


