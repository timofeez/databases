from __future__ import annotations

from fastapi import APIRouter

from api.routers.batch_import import router as batch_import_router
from api.routers.clients import router as clients_router
from api.routers.instruments import router as instruments_router
from api.routers.inspection_reports import router as inspection_reports_router
from api.routers.part_usages import router as part_usages_router
from api.routers.performance import router as performance_router
from api.routers.parts import router as parts_router
from api.routers.repair_history import router as repair_history_router
from api.routers.repair_orders import router as repair_orders_router
from api.routers.repair_tasks import router as repair_tasks_router
from api.routers.reports import router as reports_router
from api.routers.search import router as search_router
from api.routers.technicians import router as technicians_router
from api.routers.users import router as users_router

api_router = APIRouter()

api_router.include_router(search_router)
api_router.include_router(users_router)
api_router.include_router(clients_router)
api_router.include_router(technicians_router)
api_router.include_router(instruments_router)
api_router.include_router(parts_router)
api_router.include_router(repair_orders_router)
api_router.include_router(repair_tasks_router)
api_router.include_router(part_usages_router)
api_router.include_router(inspection_reports_router)
api_router.include_router(repair_history_router)
api_router.include_router(batch_import_router)
api_router.include_router(reports_router)
api_router.include_router(performance_router)


