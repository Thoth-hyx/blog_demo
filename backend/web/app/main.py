from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import logging

from app.config import settings
from app.database import init_db
from app.routers import (
    auth_router,
    users_router,
    categories_router,
    tags_router,
    articles_router,
    stats_router
)
from app.routers.upload import router as upload_router
from app.routers.monitoring import router as monitoring_router
from app.services.scheduler import scheduler
from app.services.memory_manager import init_memory_system, get_memory_monitor

logger = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent.parent / "static"
UPLOADS_DIR = Path(__file__).parent.parent / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    
    init_memory_system()
    logger.info("Memory system initialized")
    
    await scheduler.start()
    logger.info("Scheduler started")
    
    memory_monitor = get_memory_monitor()
    initial_memory = memory_monitor.get_current_memory_usage()
    logger.info(f"Initial memory usage: {initial_memory.rss_mb:.2f}MB")
    
    yield
    
    await scheduler.stop()
    logger.info("Application shutdown complete")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(categories_router, prefix="/api")
app.include_router(tags_router, prefix="/api")
app.include_router(articles_router, prefix="/api")
app.include_router(stats_router, prefix="/api")
app.include_router(upload_router, prefix="/api")
app.include_router(monitoring_router, prefix="/api")


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = STATIC_DIR / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(STATIC_DIR / "index.html")
