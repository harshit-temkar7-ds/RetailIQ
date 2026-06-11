"""
main.py — FastAPI application entry-point.

Start the server:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from config import settings
from app.api import api_router
from app.utils.logger import logger
from app.utils.exceptions import AppBaseError, app_exception_handler, generic_exception_handler


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} starting up…")
    db_path = settings.DATA_DIR / "retail_sales.db"
    if not db_path.exists():
        logger.warning(
            "Database not found. Run `python sample_data_generator.py` before making data requests."
        )
    yield
    logger.info("👋 Application shutting down.")


# ── App factory ───────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
app.add_exception_handler(AppBaseError, app_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    t0 = time.perf_counter()
    response = await call_next(request)
    elapsed = round((time.perf_counter() - t0) * 1000, 2)
    response.headers["X-Process-Time-Ms"] = str(elapsed)
    logger.debug(f"{request.method} {request.url.path} → {response.status_code} ({elapsed}ms)")
    return response

# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(api_router)

# ── Dashboard HTML ────────────────────────────────────────────────────────────

_TEMPLATE = Path(__file__).parent / "app" / "templates" / "dashboard.html"

@app.get("/", include_in_schema=False)
async def serve_dashboard():
    if _TEMPLATE.exists():
        return FileResponse(str(_TEMPLATE), media_type="text/html")
    return JSONResponse({"message": "Dashboard template not found."}, status_code=404)


# ── Root info ─────────────────────────────────────────────────────────────────

@app.get("/info", tags=["Meta"])
async def app_info():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "dashboard": "/",
        "api_prefix": "/api/v1",
        "endpoints": {
            "health":    "/api/v1/health",
            "kpi":       "/api/v1/kpi",
            "sales":     "/api/v1/sales",
            "customers": "/api/v1/customers",
            "regions":   "/api/v1/regions",
            "analytics": "/api/v1/analytics",
        },
    }


# ── Dev runner ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
