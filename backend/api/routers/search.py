from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def full_text_search(q: str = Query(..., min_length=2), limit: int = Query(default=20, ge=1, le=100), db: Session = Depends(get_db)):
    """
    Полнотекстовый поиск по нескольким сущностям (PostgreSQL FTS, russian):
    - client (ФИО/телефон/email)
    - instrument (тип/бренд/модель/серийник/заметки)
    - repair_order (номер/описание/статус/приоритет)
    - part (название/номер/категория/поставщик)
    """
    tsq = {"q": q, "limit": limit}

    clients = db.execute(
        text(
            """
            SELECT id, full_name, phone, email
            FROM client
            WHERE to_tsvector('russian',
                COALESCE(full_name,'') || ' ' || COALESCE(phone,'') || ' ' || COALESCE(email,'')
            ) @@ plainto_tsquery('russian', :q)
            ORDER BY ts_rank(
                to_tsvector('russian', COALESCE(full_name,'') || ' ' || COALESCE(phone,'') || ' ' || COALESCE(email,'')),
                plainto_tsquery('russian', :q)
            ) DESC
            LIMIT :limit
            """
        ),
        tsq,
    )
    instruments = db.execute(
        text(
            """
            SELECT id, client_id, instrument_type, brand, model, serial_number
            FROM instrument
            WHERE to_tsvector('russian',
                COALESCE(instrument_type,'') || ' ' || COALESCE(brand,'') || ' ' || COALESCE(model,'') || ' ' ||
                COALESCE(serial_number,'') || ' ' || COALESCE(notes,'')
            ) @@ plainto_tsquery('russian', :q)
            ORDER BY ts_rank(
                to_tsvector('russian',
                    COALESCE(instrument_type,'') || ' ' || COALESCE(brand,'') || ' ' || COALESCE(model,'') || ' ' ||
                    COALESCE(serial_number,'') || ' ' || COALESCE(notes,'')
                ),
                plainto_tsquery('russian', :q)
            ) DESC
            LIMIT :limit
            """
        ),
        tsq,
    )
    orders = db.execute(
        text(
            """
            SELECT id, order_number, status, priority, instrument_id, technician_id
            FROM repair_order
            WHERE to_tsvector('russian',
                COALESCE(order_number,'') || ' ' || COALESCE(problem_description,'') || ' ' ||
                COALESCE(status,'') || ' ' || COALESCE(priority,'')
            ) @@ plainto_tsquery('russian', :q)
            ORDER BY ts_rank(
                to_tsvector('russian',
                    COALESCE(order_number,'') || ' ' || COALESCE(problem_description,'') || ' ' ||
                    COALESCE(status,'') || ' ' || COALESCE(priority,'')
                ),
                plainto_tsquery('russian', :q)
            ) DESC
            LIMIT :limit
            """
        ),
        tsq,
    )
    parts = db.execute(
        text(
            """
            SELECT id, part_name, part_number, category, supplier
            FROM part
            WHERE to_tsvector('russian',
                COALESCE(part_name,'') || ' ' || COALESCE(part_number,'') || ' ' ||
                COALESCE(category,'') || ' ' || COALESCE(supplier,'')
            ) @@ plainto_tsquery('russian', :q)
            ORDER BY ts_rank(
                to_tsvector('russian',
                    COALESCE(part_name,'') || ' ' || COALESCE(part_number,'') || ' ' ||
                    COALESCE(category,'') || ' ' || COALESCE(supplier,'')
                ),
                plainto_tsquery('russian', :q)
            ) DESC
            LIMIT :limit
            """
        ),
        tsq,
    )

    return {
        "q": q,
        "limit": limit,
        "results": {
            "clients": [dict(r._mapping) for r in clients],
            "instruments": [dict(r._mapping) for r in instruments],
            "repair_orders": [dict(r._mapping) for r in orders],
            "parts": [dict(r._mapping) for r in parts],
        },
    }



