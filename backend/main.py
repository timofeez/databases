from __future__ import annotations

import logging
import os

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from api.router import api_router
from database import SessionLocal
from seed import seed_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ИС: мастерская ремонта музыкальных инструментов (Swagger)")


@app.exception_handler(IntegrityError)
async def integrity_error_handler(_: Request, exc: IntegrityError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "Нарушение ограничений целостности (UNIQUE/FK/CHECK).", "error": str(exc.orig)},
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(_: Request, exc: SQLAlchemyError):
    logger.error("Database error: %s", exc)
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"detail": "Ошибка базы данных."})


app.include_router(api_router)


@app.on_event("startup")
def auto_seed_on_startup() -> None:
    enabled = os.getenv("AUTO_SEED", "0").strip().lower() in {"1", "true", "yes", "on"}
    if not enabled:
        return
    logger.info("AUTO_SEED enabled: seeding database with Faker (if empty).")
    db = SessionLocal()
    try:
        seed_data(db)
    except Exception as e:
        db.rollback()
        logger.error("AUTO_SEED failed: %s", e)
    finally:
        db.close()