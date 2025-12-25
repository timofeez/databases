from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db

router = APIRouter(tags=["reports"])


@router.get("/audit-log")
def audit_log(
    table_name: Optional[str] = None,
    record_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    rows = db.execute(
        text(
            """
            select *
            from audit_log
            where (:table_name is null or table_name = :table_name)
              and (:record_id is null or record_id = :record_id)
            order by changed_at desc
            limit :limit offset :skip
            """
        ),
        {"table_name": table_name, "record_id": record_id, "skip": skip, "limit": limit},
    )
    return [dict(r._mapping) for r in rows]


@router.get("/statistics/technicians")
def technician_statistics(db: Session = Depends(get_db)):
    rows = db.execute(text("select * from technician_statistics order by total_revenue desc"))
    return [dict(r._mapping) for r in rows]


@router.get("/statistics/financial")
def financial_statistics(db: Session = Depends(get_db)):
    rows = db.execute(text("select * from financial_statistics"))
    return [dict(r._mapping) for r in rows]


@router.get("/statistics/low-stock")
def low_stock_parts(db: Session = Depends(get_db)):
    rows = db.execute(text("select * from low_stock_parts"))
    return [dict(r._mapping) for r in rows]


@router.get("/functions/order-cost/{order_id}")
def fn_order_cost(order_id: int, db: Session = Depends(get_db)):
    val = db.execute(text("select calculate_order_total_cost(:order_id)"), {"order_id": order_id}).scalar()
    return {"order_id": order_id, "total_cost": val}


@router.get("/functions/orders-report")
def fn_orders_report(start_date: date, end_date: date, db: Session = Depends(get_db)):
    rows = db.execute(
        text("select * from get_orders_report(:start_date, :end_date)"),
        {"start_date": start_date, "end_date": end_date},
    )
    return [dict(r._mapping) for r in rows]


@router.get("/functions/parts-statistics")
def fn_parts_statistics(db: Session = Depends(get_db)):
    rows = db.execute(text("select * from get_parts_statistics()"))
    return [dict(r._mapping) for r in rows]


@router.get("/reports/repair-order-details")
def report_repair_order_details(skip: int = 0, limit: int = 200, db: Session = Depends(get_db)):
    rows = db.execute(
        text("select * from repair_order_details order by id desc limit :limit offset :skip"),
        {"skip": skip, "limit": limit},
    )
    return [dict(r._mapping) for r in rows]






