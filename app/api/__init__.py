from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.kpi import router as kpi_router
from app.api.sales import router as sales_router
from app.api.customers import router as customers_router
from app.api.region import router as region_router
from app.api.analytics import router as analytics_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router)
api_router.include_router(kpi_router)
api_router.include_router(sales_router)
api_router.include_router(customers_router)
api_router.include_router(region_router)
api_router.include_router(analytics_router)

__all__ = ["api_router"]
